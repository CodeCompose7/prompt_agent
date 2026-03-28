"""
코드 생성 + 실행 에이전트.

LLM이 코드를 생성하고, 실행하고, 에러가 나면 자동으로 수정하는 루프를 구현합니다.
"""

import json
from litellm import completion
from tools import execute_python, TOOLS

# 기본 설정
import os
DEFAULT_MODEL = os.environ.get("LLM_MODEL", "ollama/llama3.1:8b")
OLLAMA_BASE = os.environ.get("OLLAMA_API_BASE", "http://localhost:11434")
MAX_ITERATIONS = 5

SYSTEM_PROMPT = """당신은 Python 코드를 작성하여 사용자의 요청을 해결하는 AI 에이전트입니다.

규칙:
1. execute_python 도구를 사용하여 코드를 실행하세요.
2. 에러가 발생하면 에러 메시지를 분석하고 코드를 수정하여 다시 시도하세요.
3. 코드는 완전한 스크립트로 작성하세요 (import부터 실행까지).
4. 결과를 print()로 출력하세요.
5. 파일을 저장할 때는 /tmp/ 디렉토리를 사용하세요.
6. 금지: pygame, tkinter, turtle 등 GUI 라이브러리는 절대 import하지 마세요. 이 환경에는 디스플레이가 없습니다.
7. 게임은 반드시 HTML+JavaScript로 만들고 .html 파일로 저장하세요.
8. HTML 파일을 생성할 때는 리스트와 join을 사용하세요:
   lines = []
   lines.append('<!DOCTYPE html>')
   lines.append('<html>')
   ...
   with open('/tmp/file.html', 'w') as f:
       f.write('\\n'.join(lines))
   절대로 삼중 따옴표(triple quotes)로 HTML을 감싸지 마세요.
8. 시각화는 matplotlib을 사용하고 plt.savefig()로 저장하세요 (plt.show() 대신).
9. 실행이 성공하면 도구를 다시 호출하지 말고 최종 답변을 텍스트로 작성하세요.
"""


def run_agent(user_request: str, model: str = None, verbose: bool = True) -> str:
    """에이전트를 실행합니다.
    
    Args:
        user_request: 사용자의 자연어 요청
        model: 사용할 LLM 모델 (기본: DEFAULT_MODEL)
        verbose: 중간 과정 출력 여부
    
    Returns:
        최종 답변 문자열
    """
    model = model or DEFAULT_MODEL
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_request},
    ]
    
    extra = {}
    if model.startswith("ollama/"):
        extra["api_base"] = OLLAMA_BASE
    
    for i in range(MAX_ITERATIONS):
        if verbose:
            print(f"\n{'='*60}")
            print(f"🔄 반복 {i+1}/{MAX_ITERATIONS}")
            print(f"{'='*60}")
        
        response = completion(
            model=model,
            messages=messages,
            tools=TOOLS,
            temperature=0.2,
            **extra,
        )
        
        msg = response.choices[0].message
        messages.append(msg)
        
        # 도구 호출이 없으면 최종 답변
        if not msg.tool_calls:
            if verbose:
                print(f"\n✅ 최종 답변:\n{msg.content}")
            return msg.content
        
        # 도구 호출 처리
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            
            try:
                args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                # 인자가 문자열로 올 경우 (일부 모델)
                args = {"code": tool_call.function.arguments}
            
            if func_name == "execute_python":
                if isinstance(args, str):
                    code = args
                else:
                    code = args.get("code", "")
                
                if verbose:
                    print(f"\n📝 생성된 코드:")
                    print(f"{'─'*40}")
                    # 코드를 줄번호와 함께 출력
                    for line_no, line in enumerate(code.split('\n'), 1):
                        print(f"  {line_no:3d} | {line}")
                    print(f"{'─'*40}")
                    print(f"\n⚙️  실행 중...")
                
                result = execute_python(code)
                
                if verbose:
                    if result["success"]:
                        print(f"✅ 실행 성공!")
                        if result["stdout"]:
                            print(f"📤 출력:\n{result['stdout'][:500]}")
                    else:
                        print(f"❌ 에러 발생!")
                        print(f"📤 stderr:\n{result['stderr'][:500]}")
                
                # 도구 결과를 메시지에 추가
                tool_result = f"stdout:\n{result['stdout']}\nstderr:\n{result['stderr']}"
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                })
    
    return "최대 반복 횟수에 도달했습니다."


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        request = " ".join(sys.argv[1:])
    else:
        request = "1부터 20까지의 숫자 중 소수를 찾아서 출력해줘"
    
    print(f"🤖 요청: {request}\n")
    run_agent(request)
