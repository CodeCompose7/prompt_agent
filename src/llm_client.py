"""
LiteLLM 기반 통합 LLM 클라이언트.

model 파라미터 하나만 바꾸면 provider를 전환할 수 있습니다:
  - "ollama/llama3.1:8b"                 → 로컬 Ollama
  - "ollama/qwen2.5:7b"                  → 로컬 Ollama (다른 모델)
  - "openai/gpt-4o"                      → OpenAI API (OPENAI_API_KEY 필요)
  - "anthropic/claude-sonnet-4-20250514" → Claude API (ANTHROPIC_API_KEY 필요)
"""

import os
from litellm import completion

# 기본 모델 설정 — 환경변수로 오버라이드 가능
DEFAULT_MODEL = os.environ.get("LLM_MODEL", "ollama/llama3.1:8b")
OLLAMA_BASE = os.environ.get("OLLAMA_API_BASE", "http://localhost:11434")


def chat(messages, model=None, temperature=0.7, tools=None, **kwargs):
    """통합 LLM 호출 함수."""
    model = model or DEFAULT_MODEL
    extra = {}
    if model.startswith("ollama/"):
        extra["api_base"] = OLLAMA_BASE
    return completion(
        model=model,
        messages=messages,
        temperature=temperature,
        tools=tools,
        **extra,
        **kwargs,
    )


def simple_ask(prompt, model=None, system=None, temperature=0.7):
    """간단한 질의 헬퍼 — 문자열 하나를 받아 문자열 하나를 반환."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    resp = chat(messages, model=model, temperature=temperature)
    return resp.choices[0].message.content
