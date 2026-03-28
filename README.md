# 프롬프트 엔지니어링과 AI 에이전트 설계 — 강의 코드

이 레포지토리는 **"프롬프트 엔지니어링과 AI 에이전트 설계"** 특강에서 사용하는 데모 코드입니다.

## 빠른 시작

### 방법 1: 로컬 환경 (권장 — 간단)

```bash
# 1. Ollama 설치 (https://ollama.com)
brew install ollama  # macOS
# 또는 https://ollama.com/download 에서 다운로드

# 2. 모델 다운로드
ollama pull llama3.1:8b

# 3. Python 패키지 설치
pip install -r requirements.txt

# 4. Jupyter Notebook 실행
jupyter notebook notebooks/
```

### 방법 2: Docker Compose

```bash
# 1. 호스트에서 Ollama 실행 (GPU 사용을 위해)
ollama serve

# 2. 모델 다운로드
ollama pull llama3.1:8b

# 3. Docker Compose 실행
docker compose up

# 4. http://localhost:8888 접속
```

### 방법 3: 원격 Ollama + Docker Compose (SSH 포트 포워딩)

로컬에 GPU가 없는 경우, 원격 서버의 Ollama를 SSH 터널로 연결하여 사용할 수 있습니다.

```bash
# 1. SSH 포트 포워딩 (원격 Ollama → 로컬 11434 포트)
ssh -L 11434:localhost:11434 username@ssh_computer_ip

# 2. 새 터미널에서 연결 확인
curl http://localhost:11434/api/tags

# 3. Docker Compose 실행
docker compose up

# 4. http://localhost:8888 접속
```

> SSH 터널이 연결된 동안 로컬에서 Ollama를 실행한 것과 동일하게 동작합니다.

## 노트북 구성

| 파일                       | 강의 파트     | 내용                                                          |
| -------------------------- | ------------- | ------------------------------------------------------------- |
| `01_prompt_basics.ipynb`   | 도입 + Part 1 | 프롬프트 원리, 핵심 테크닉 (Temperature, 역할, Few-shot, CoT) |
| `02_prompt_patterns.ipynb` | Part 2        | 역할 기반 설계, 프롬프트 반복 개선 v1→v4                      |
| `03_code_agent.ipynb`      | Part 3        | 🎮 코드 생성+실행 에이전트 (뱀 게임, 웹 크롤러, 차트 생성)     |
| `04_langgraph_intro.ipynb` | Part 4        | LangGraph 개념 소개, 프레임워크 비교                          |

## 핵심 포인트

이 코드에서 `model` 파라미터 하나만 바꾸면 다른 LLM을 사용할 수 있습니다:

```python
from litellm import completion

# 로컬 (무료)
response = completion(model="ollama/llama3.1:8b", messages=[...])

# OpenAI (API 키 필요)
response = completion(model="openai/gpt-4o", messages=[...])

# Claude (API 키 필요)
response = completion(model="anthropic/claude-sonnet-4-20250514", messages=[...])
```

## 문의

강의 관련 문의는 이메일로 연락 주세요.
