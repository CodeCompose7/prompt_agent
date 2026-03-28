"""
에이전트 데모용 도구 함수.

execute_python: Docker 컨테이너 또는 subprocess에서 Python 코드를 안전하게 실행합니다.
"""

import subprocess
import tempfile
import os

# Docker 샌드박스 사용 여부 — 환경변수로 제어
USE_DOCKER = os.environ.get("USE_DOCKER_SANDBOX", "false").lower() == "true"
SANDBOX_CONTAINER = os.environ.get("SANDBOX_CONTAINER", "sandbox")


def execute_python(code: str, timeout: int = 30) -> dict:
    """Python 코드를 실행하고 결과를 반환합니다.
    
    Returns:
        {"stdout": str, "stderr": str, "returncode": int, "success": bool}
    """
    if USE_DOCKER:
        return _run_in_docker(code, timeout)
    else:
        return _run_in_subprocess(code, timeout)


def _run_in_docker(code: str, timeout: int) -> dict:
    """Docker 컨테이너에서 코드를 격리 실행."""
    try:
        result = subprocess.run(
            ["docker", "exec", SANDBOX_CONTAINER, "python3", "-c", code],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"실행 시간 초과 ({timeout}초)",
            "returncode": -1,
            "success": False,
        }
    except FileNotFoundError:
        return {
            "stdout": "",
            "stderr": "Docker가 설치되지 않았거나 sandbox 컨테이너가 실행 중이 아닙니다.",
            "returncode": -1,
            "success": False,
        }


def _run_in_subprocess(code: str, timeout: int) -> dict:
    """로컬 subprocess에서 코드 실행 (Docker 없을 때 fallback)."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        tmp_path = f.name
    try:
        result = subprocess.run(
            ["python3", tmp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"실행 시간 초과 ({timeout}초)",
            "returncode": -1,
            "success": False,
        }
    finally:
        os.unlink(tmp_path)


# LLM tool calling에서 사용할 도구 정의 (OpenAI function calling 형식)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_python",
            "description": (
                "Python 코드를 실행하고 stdout/stderr를 반환합니다. "
                "데이터 분석, 계산, 파일 생성, 게임 개발 등에 사용합니다. "
                "pygame, matplotlib 등 라이브러리를 사용할 수 있습니다."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "실행할 Python 코드 (전체 스크립트)",
                    }
                },
                "required": ["code"],
            },
        },
    }
]
