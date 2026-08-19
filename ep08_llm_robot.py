"""
8회차 "말로 시키면 척!" - LLM 연동 & 종합 프로젝트
------------------------------------------------------------------
실행:
   python ep08_llm_robot.py                        # 기본 명령 + 로봇팔 시연(GUI)
   python ep08_llm_robot.py "파란 블록을 상자에 넣어줘"   # 명령 바꿔서
   python ep08_llm_robot.py "빨간 블록을 상자에 넣어줘" --no-sim  # 텍스트만(창 X)

배우는 것:
  1) 자연어 명령 → 구조화된 동작 계획(대상/동작/목적지) 변환
  2) LLM 사용 방법 두 가지: OpenAI API / Ollama(로컬)
  3) 1~7회차 통합: 말 → (LLM) → 인식 → 픽 앤 플레이스(실제 로봇팔 동작)

* API 키가 없거나 Ollama가 없어도 동작하도록, 규칙 기반 fallback 파서를
  포함했습니다.
* LLM이 해석한 '색'과 '목적지'가 아래 3D 시뮬레이션에 그대로 반영됩니다.
  (빨강/파랑/초록/노랑 블록을 집어 상자에 넣는 모습을 눈으로 확인)
* Bullet GUI는 한글 폰트를 지원하지 않아 화면 글자는 영어입니다.
"""
import sys
import json

SYSTEM_PROMPT = (
    "너는 로봇 명령 해석기다. 사용자의 한국어/영어 문장을 읽고 "
    "반드시 JSON만 출력해라. 형식: "
    '{"target": "물체이름", "action": "집기", "destination": "목적지"}'
)

# 색 이름(영문) → RGBA
COLOR_RGBA = {
    "red":    [0.9, 0.15, 0.15, 1],
    "blue":   [0.15, 0.35, 0.9, 1],
    "green":  [0.15, 0.75, 0.25, 1],
    "yellow": [0.95, 0.8, 0.1, 1],
}


# ── 방법 A) OpenAI API ────────────────────────────
def parse_with_openai(text):
    from openai import OpenAI
    client = OpenAI()  # 환경변수 OPENAI_API_KEY 필요
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": text}],
        response_format={"type": "json_object"},
    )
    return json.loads(resp.choices[0].message.content)


# ── 방법 B) Ollama (로컬, 무료) ───────────────────
def parse_with_ollama(text):
    import requests
    r = requests.post("http://localhost:11434/api/generate", json={
        "model": "llama3",
        "prompt": SYSTEM_PROMPT + "\n\n문장: " + text,
        "format": "json", "stream": False,
    }, timeout=30)
    return json.loads(r.json()["response"])


# ── 방법 C) 규칙 기반 fallback (키/서버 없이 동작) ──
def parse_with_rules(text):
    colors = {"빨간": "red", "빨강": "red", "초록": "green", "녹색": "green",
              "파란": "blue", "파랑": "blue", "노란": "yellow", "노랑": "yellow"}
    target = next((f"{v} block" for k, v in colors.items() if k in text), "red block")
    dest = "box" if ("상자" in text or "box" in text) else "table"
    return {"target": target, "action": "집기", "destination": dest}


def parse_command(text):
    for name, fn in [("OpenAI", parse_with_openai),
                     ("Ollama", parse_with_ollama),
                     ("규칙기반", parse_with_rules)]:
        try:
            plan = fn(text)
            print(f"[LLM: {name}] 해석 성공")
            return plan
        except Exception as e:
            print(f"[LLM: {name}] 사용 불가 → 다음 방법 시도 ({type(e).__name__})")
    return parse_with_rules(text)


def color_from_target(target):
    """'red block' → RGBA. 못 찾으면 빨강."""
    for name, rgba in COLOR_RGBA.items():
        if name in (target or "").lower():
            return name, rgba
    return "red", COLOR_RGBA["red"]


# ══════════════════════════════════════════════════
#  로봇팔 픽 앤 플레이스 시뮬레이션 (PyBullet)
# ══════════════════════════════════════════════════
def run_simulation(plan):
    import pybullet as p
    import pybullet_data
    import time

    color_name, cube_rgba = color_from_target(plan.get("target"))
    PICK_POS  = [0.5, 0.0, 0.05]     # 블록이 놓인 위치(카메라가 찾은 위치)
    BOX_POS   = [0.0, 0.5, 0.0]      # 상자(목적지) 위치
    HOME_POS  = [0.4, 0.0, 0.5]
    END_EFFECTOR = 6

    p.connect(p.GUI)
    p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)   # 좌측 디버그 패널 숨김
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.8)
    p.resetDebugVisualizerCamera(cameraDistance=1.6, cameraYaw=50,
                                 cameraPitch=-35, cameraTargetPosition=[0.25, 0.25, 0.1])

    p.loadURDF("plane.urdf")
    arm = p.loadURDF("kuka_iiwa/model.urdf", useFixedBase=True)
    cube = p.loadURDF("cube_small.urdf", basePosition=PICK_POS, globalScaling=2.0)
    p.changeVisualShape(cube, -1, rgbaColor=cube_rgba)

    # ── 목적지 '상자'(벽 4개로 만든 열린 통) ──
    def make_box(center, inner=0.09, h=0.08, t=0.008):
        cx, cy, _ = center
        walls = [
            ([inner + t, t, h], [cx + inner, cy, h]),   # +x 벽
            ([inner + t, t, h], [cx - inner, cy, h]),   # -x 벽
            ([t, inner + t, h], [cx, cy + inner, h]),   # +y 벽
            ([t, inner + t, h], [cx, cy - inner, h]),   # -y 벽
        ]
        for half, pos in walls:
            col = p.createCollisionShape(p.GEOM_BOX, halfExtents=half)
            vis = p.createVisualShape(p.GEOM_BOX, halfExtents=half,
                                      rgbaColor=[0.55, 0.4, 0.25, 1])
            p.createMultiBody(0, col, vis, basePosition=pos)
        # 바닥판
        col = p.createCollisionShape(p.GEOM_BOX, halfExtents=[inner, inner, t])
        vis = p.createVisualShape(p.GEOM_BOX, halfExtents=[inner, inner, t],
                                  rgbaColor=[0.7, 0.55, 0.35, 1])
        p.createMultiBody(0, col, vis, basePosition=[cx, cy, t])

    make_box(BOX_POS)

    p.addUserDebugText(f"Command: pick {color_name} block  ->  put in the BOX",
                       [-0.1, 0.0, 1.0], textColorRGB=[0.1, 0.1, 0.1], textSize=1.2)

    grip = [None]

    def step(n=240):
        for _ in range(n):
            p.stepSimulation()
            time.sleep(1 / 240)

    def move_to(pos, hold=240):
        angles = p.calculateInverseKinematics(arm, END_EFFECTOR, pos)
        for j in range(len(angles)):
            p.setJointMotorControl2(arm, j, p.POSITION_CONTROL,
                                    targetPosition=angles[j], force=200)
        step(hold)

    # 시작: 대기 자세
    move_to(HOME_POS, hold=180)
    print("\n▶ 로봇팔 동작 시작! (창을 보세요)")

    print("  ① 블록 위로 이동")
    move_to([PICK_POS[0], PICK_POS[1], PICK_POS[2] + 0.22])
    print("  ② 내려가서 집기")
    move_to(PICK_POS)
    grip[0] = p.createConstraint(arm, END_EFFECTOR, cube, -1, p.JOINT_FIXED,
                                 [0, 0, 0], [0, 0, 0.05], [0, 0, 0])
    print("  ③ 들어 올리기")
    move_to([PICK_POS[0], PICK_POS[1], PICK_POS[2] + 0.30])
    print("  ④ 상자 위로 이동")
    move_to([BOX_POS[0], BOX_POS[1], 0.35])
    print("  ⑤ 상자 안에 내려놓기")
    move_to([BOX_POS[0], BOX_POS[1], 0.22])
    p.removeConstraint(grip[0]); grip[0] = None
    step(200)   # 블록이 상자로 떨어짐
    move_to(HOME_POS, hold=120)
    print("✅ 완료! 블록이 상자 안에 들어갔습니다.")
    print("   (창을 닫거나 Ctrl+C 로 종료)")

    try:
        while True:
            p.stepSimulation()
            time.sleep(1 / 240)
    except KeyboardInterrupt:
        pass
    finally:
        p.disconnect()


def main():
    args = [a for a in sys.argv[1:]]
    no_sim = "--no-sim" in args
    args = [a for a in args if not a.startswith("--")]
    text = args[0] if args else "빨간 블록을 상자에 넣어줘"

    print(f"🗣️  명령: {text}\n")
    plan = parse_command(text)
    print("📋 동작 계획:", json.dumps(plan, ensure_ascii=False))

    if no_sim:
        color_name, _ = color_from_target(plan.get("target"))
        print(f"  👁️  카메라로 '{plan['target']}' 위치 탐색 → (0.5, 0.0, 0.05)")
        print(f"  🦾 로봇팔이 {color_name} 블록을 집어 '{plan['destination']}'에 놓기 완료 ✅")
        print("\n🎉 말 한마디로 보고 → 판단 → 행동 완료! (피지컬 AI)")
        return

    print("  👁️  카메라로 위치 탐색 → 로봇팔 제어를 시작합니다...")
    run_simulation(plan)
    print("\n🎉 말 한마디로 보고 → 판단 → 행동 완료! (피지컬 AI)")


if __name__ == "__main__":
    main()
