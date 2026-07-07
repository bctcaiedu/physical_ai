#!/usr/bin/env bash
# =============================================================
#  오픈소스 기반 피지컬 AI 실무 과정 - 개발환경 원클릭 설치 스크립트
#  (2회차 "준비물 챙기기"에서 사용)
#
#  사용법:
#     bash setup_physical_ai.sh
#
#  동작:
#   - conda 가 있으면  → conda 가상환경(physical_ai) 생성
#   - conda 가 없으면  → python venv(~/physical_ai_venv) 자동 생성
#   그 안에 실습 패키지를 설치합니다. (시스템 pip 오류 방지)
# =============================================================

set -e  # 오류가 나면 즉시 중단

ENV_NAME="physical_ai"
VENV_DIR="$HOME/physical_ai_venv"
PY_VER="3.10"

echo "=============================================="
echo "  피지컬 AI 실습 환경 설치를 시작합니다 🚀"
echo "=============================================="

# sudo 준비 (root면 그대로, 아니면 sudo 사용)
if [ "$(id -u)" = "0" ]; then SUDO=""; else SUDO="sudo"; fi

PIP=""   # 실제로 사용할 pip 명령을 아래에서 결정

# ── 1. conda 우선, 없으면 venv ─────────────────────────────
if command -v conda &> /dev/null; then
  echo ""
  echo "[1/3] conda 발견 → 가상환경 '$ENV_NAME' (Python $PY_VER) 생성 중..."
  conda create -y -n "$ENV_NAME" python=$PY_VER
  source "$(conda info --base)/etc/profile.d/conda.sh"
  conda activate "$ENV_NAME"
  PIP="pip"
  echo "      → conda 환경 활성화 완료: $ENV_NAME"
  ACTIVATE_HINT="conda activate $ENV_NAME"
else
  echo ""
  echo "[1/3] conda 없음 → Python 가상환경(venv) 생성으로 진행합니다."
  echo "      (최신 우분투는 시스템 pip 설치를 막으므로 venv를 사용합니다)"

  # venv 생성에 필요한 패키지 확보
  if command -v apt-get &> /dev/null; then
    $SUDO apt-get update -y
    $SUDO apt-get install -y python3-venv python3-pip python3-full
  fi

  # 가상환경 생성 및 활성화
  python3 -m venv "$VENV_DIR"
  # shellcheck disable=SC1090
  source "$VENV_DIR/bin/activate"
  PIP="pip"
  echo "      → venv 활성화 완료: $VENV_DIR"
  ACTIVATE_HINT="source $VENV_DIR/bin/activate"
fi

# ── 2. 파이썬 패키지 설치 (가상환경 안이라 오류 없이 설치됨) ──
echo ""
echo "[2/3] 실습 패키지 설치 중... (몇 분 걸릴 수 있어요 ☕)"

$PIP install --upgrade pip

$PIP install \
  pybullet \
  numpy \
  "opencv-python" \
  "opencv-contrib-python" \
  ultralytics

# LLM 연동(8회차)용 - 선택 설치
$PIP install openai || echo "[안내] openai 설치 건너뜀(선택 사항)"

# ── 3. 설치 확인 ──────────────────────────────────────────
echo ""
echo "[3/3] 설치 확인 중..."
python - <<'PYCODE'
import sys
print("Python :", sys.version.split()[0])
for name, mod in [("PyBullet","pybullet"),("OpenCV","cv2"),("NumPy","numpy")]:
    try:
        m = __import__(mod)
        print(f"{name:8s}:", getattr(m, "__version__", "OK"))
    except Exception as e:
        print(f"{name:8s}: ❌ {e}")
try:
    import ultralytics; print("Ultralytics(YOLO): OK")
except Exception as e:
    print("Ultralytics: ❌", e)
PYCODE

echo ""
echo "=============================================="
echo "  ✅ 설치 완료!"
echo "  다음부터 실습 전에 아래로 환경을 켜세요:"
echo "     $ACTIVATE_HINT"
echo "  첫 실습 실행:  python ep02_first_sim.py"
echo "=============================================="
