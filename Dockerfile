# Python 3.11 slim 이미지 사용
FROM python:3.11-alpine AS builder

# 메타데이터 레이블
LABEL maintainer="jblim@mobigen.com"
LABEL description="News Data Pipeline Application"
LABEL version="0.1.0"

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 패키지 업데이트 및 필요한 패키지 설치
RUN apk update && apk add --no-cache \
    curl \
    ca-certificates \
    gcc \
    musl-dev \
    libffi-dev \
    openssl-dev \
    postgresql-dev \
    jpeg-dev \
    zlib-dev \
    && rm -rf /var/cache/apk/*

# 프로젝트 파일 복사
COPY pyproject.toml README.md ./
COPY src/ ./src/

# Python 패키지 설치
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

# ==================== 최종 이미지 ====================
FROM python:3.11-alpine

# 메타데이터 레이블
LABEL maintainer="jblim@mobigen.com"
LABEL description="News Data Pipeline Application"
LABEL version="0.1.0"

# 작업 디렉토리 설정
WORKDIR /app

# 런타임 의존성만 설치
RUN apk update && apk add --no-cache \
    ca-certificates \
    libpq \
    jpeg \
    zlib \
    && rm -rf /var/cache/apk/*

# 빌더 스테이지에서 Python 패키지 복사
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /app/src /app/src

# 설정 파일 디렉토리 생성 (ConfigMap에서 마운트될 위치)
RUN mkdir -p /app/config /app/logs

# 비루트 사용자 생성 및 권한 설정
RUN adduser -D -s /bin/sh mobigen && \
    chown -R mobigen:mobigen /app

# 환경 변수 기본값 설정
ENV PYTHONUNBUFFERED=1 \
    APP_CONFIG=/app/config/config.yml \
    PYTHONPATH=/app/src

USER mobigen

# 기본 명령어 설정
CMD ["python", "-m", "mobigen.main", "-c", "/app/config/config.yml"]
