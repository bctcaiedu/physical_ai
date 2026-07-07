# Docker 기반 개발환경 설치 (2회차 대체 방법)

`conda`로 직접 설치하는 대신, **Docker 컨테이너**로 실습 환경을 통째로 준비하는 방법입니다.
"내 컴퓨터에는 아무것도 안 깔고, 똑같은 환경을 통째로 받아 쓴다"는 개념이라, 버전 충돌이 없고 어느 PC에서든 동일하게 동작합니다.

## 0. 준비물

- **Windows 11 + WSL2** (GUI 창을 띄우려면 WSLg가 필요 → Windows 11 권장)
- **Docker Desktop** 설치 → 설정에서 **WSL2 integration** 켜기
  - https://www.docker.com/products/docker-desktop/

설치 확인:

```bash
docker --version
docker compose version
```

## 1. 이미지 빌드 (최초 1회)

`Dockerfile`, `requirements.txt`, 실습 `.py` 파일이 있는 폴더에서:

```bash
docker compose build
# 또는 compose 없이:  docker build -t physical-ai .
```

처음엔 우분투·파이썬·패키지를 받느라 몇 분 걸립니다. ☕

## 2. 컨테이너 실행

```bash
docker compose run --rm physical-ai
```

컨테이너 안의 bash로 들어갑니다. 이제 실습을 실행하세요:

```bash
python3 ep02_first_sim.py
python3 ep06_yolo_detect.py
```

`--rm` 은 종료 시 컨테이너를 자동 정리한다는 뜻입니다. 나올 때는 `exit`.

### compose 없이 실행하려면

```bash
docker build -t physical-ai .
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v /mnt/wslg:/mnt/wslg \
  -v $(pwd):/workspace \
  physical-ai
```

## 3. GUI 창(PyBullet·OpenCV)이 안 뜰 때

PyBullet/OpenCV 창은 호스트의 X 서버로 내보내집니다. WSL2 터미널(우분투)에서 실행하면 WSLg가 자동으로 처리합니다.

- **DISPLAY 확인**: 컨테이너 안에서 `echo $DISPLAY` → 값이 비어 있으면 `export DISPLAY=:0`
- 그래도 안 뜨면 웹캠·GUI가 필요 없는 실습(`ep08_llm_robot.py`)부터 확인
- 리눅스(호스트)에서 X 접근 허용이 필요하면: `xhost +local:docker`

## 4. conda 방식 vs Docker 방식

| | conda (`setup_physical_ai.sh`) | Docker |
|---|---|---|
| 설치 위치 | 내 PC에 직접 | 격리된 컨테이너 |
| 장점 | 간단, GUI 잘 됨 | 버전 충돌 0, 어디서나 동일 |
| 단점 | PC마다 환경 차이 가능 | Docker Desktop 필요, GUI 설정 한 번 필요 |
| 추천 | 개인 학습 | 여러 PC·강의실 배포 |

둘 중 편한 방법 하나만 쓰면 됩니다. 강의실처럼 여러 대에 똑같이 깔아야 할 때 Docker가 특히 유리합니다.
