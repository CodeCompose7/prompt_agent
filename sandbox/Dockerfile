FROM python:3.11-slim

# 게임/시각화용 라이브러리
RUN pip install --no-cache-dir \
    pygame>=2.5.0 \
    matplotlib>=3.8.0 \
    requests>=2.31.0 \
    beautifulsoup4>=4.12.0

# 보안: 비root 사용자로 실행
RUN useradd -m sandboxuser
USER sandboxuser
WORKDIR /tmp

CMD ["tail", "-f", "/dev/null"]
