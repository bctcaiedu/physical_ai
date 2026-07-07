# =============================================================
#  오픈소스 기반 피지컬 AI 실무 과정 - 개발환경 (Docker)
#  베이스: Ubuntu 22.04 + Python 3.10
#  포함: PyBullet · NumPy · OpenCV · YOLOv8(ultralytics)
# =============================================================
FROM ubuntu:22.04

# 설치 중 대화형 질문 방지
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# ── 시스템 패키지 (GUI/OpenGL 포함: PyBullet·OpenCV 창 표시용) ──
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip python3-dev \
    libgl1-mesa-glx libglu1-mesa mesa-utils \
    libglib2.0-0 libsm6 libxext6 libxrender1 libxi6 \
    x11-apps \
    git wget ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# ── 파이썬 패키지 ──
WORKDIR /workspace
COPY requirements.txt .
RUN pip3 install --no-cache-dir --upgrade pip \
 && pip3 install --no-cache-dir -r requirements.txt

# ── 실습 스크립트 복사 ──
COPY . /workspace

# 컨테이너 시작 시 bash 진입
CMD ["/bin/bash"]
