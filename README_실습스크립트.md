# 오픈소스 기반 피지컬 AI 실무 과정 — 실습 스크립트

각 회차 강의(`physical_ai_ep0X.html`)의 슬라이드에 나온 코드를 실제 실행 가능한 파일로 정리한 것입니다.

## 설치 (2회차) — 두 가지 방법 중 택 1

### 방법 A) conda 스크립트 (내 PC에 직접 설치)

```bash
bash setup_physical_ai.sh        # conda 환경 + 필요한 패키지 한 번에 설치
conda activate physical_ai
```

수동 설치(가상환경 사용 — 최신 우분투 권장):

```bash
sudo apt install -y python3-venv python3-pip
python3 -m venv ~/physical_ai_venv
source ~/physical_ai_venv/bin/activate
pip install pybullet numpy opencv-python opencv-contrib-python ultralytics openai
```

> ⚠️ 우분투 24.04 등에서 `pip install`이 `error: externally-managed-environment`로 막히면,
> 위처럼 **venv(가상환경) 안에서** 설치하면 됩니다. (스크립트는 이를 자동 처리합니다)
> 이후 실습할 때마다 `source ~/physical_ai_venv/bin/activate` 로 환경을 켜세요.

### 방법 B) Docker (격리된 컨테이너로 통째 설치) ★ 추천: 여러 PC 배포 시

```bash
docker compose build                    # 최초 1회 이미지 빌드
docker compose run --rm physical-ai     # 컨테이너 진입 후 실습 실행
```

자세한 절차·GUI 설정은 **`README_docker.md`** 참고. 관련 파일: `Dockerfile`, `requirements.txt`, `docker-compose.yml`

## 회차별 실습 파일

| 회차 | 파일 | 실행 | 내용 |
|------|------|------|------|
| 2 | `ep02_first_sim.py` | `python ep02_first_sim.py` | 시뮬레이터 첫 실행, 샘플 로봇 + 중력 |
| 3 | `ep03_build_scene.py` | `python ep03_build_scene.py` | 테이블·큐브·로봇팔 배치, 중력·마찰·질량 실험 |
| 4 | `ep04_joint_control.py` | `python ep04_joint_control.py` | 슬라이더 / 목표 각도로 관절 제어 |
| 5 | `ep05_pick_and_place.py` | `python ep05_pick_and_place.py` | 역기구학 + 픽 앤 플레이스 |
| 6 | `ep06_yolo_detect.py` | `python ep06_yolo_detect.py [이미지]` | YOLOv8 이미지·웹캠 물체 인식 |
| 7 | `ep07_aruco_robot.py` | `python ep07_aruco_robot.py` | ArUco 마커 위치 추정 + 로봇 연동 |
| 8 | `ep08_llm_robot.py` | `python ep08_llm_robot.py "빨간 블록 집어줘"` | LLM 자연어 → 로봇 동작 통합 |

## 참고 사항

- **교육용 단순화**: 실습이 쉽도록 KUKA iiwa 로봇팔과 PyBullet 기본 모델을 사용했습니다. 5회차의 '집기'는 그리퍼가 없는 모델이라 constraint(제약)로 흉내 냅니다.
- **하드웨어 필요 실습**: 6·7회차는 웹캠, 8회차의 OpenAI/Ollama는 API 키 또는 로컬 모델이 필요합니다. 없어도 동작하도록 대체(fallback) 코드를 넣어 두었습니다.
- **ArUco 마커 만들기**: https://chev.me/arucogen (딕셔너리 4x4_50)
- 각 파일 상단 주석에 "바꿔보기" 실험 포인트가 표시되어 있습니다. 값을 바꿔가며 결과를 관찰해 보세요.
