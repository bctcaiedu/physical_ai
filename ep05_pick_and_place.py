"""
5회차 "물건을 집어 옮겨라" - 로봇팔로 간단 픽 앤 플레이스 (버튼 실행)
------------------------------------------------------------------
실행:  python ep05_pick_and_place.py

배우는 것:
  1) 역기구학(calculateInverseKinematics)으로 목표 좌표 → 관절 각도
  2) move_to() 로 그리퍼(팔 끝)를 목표 좌표로 이동
  3) pick_and_place(집는 위치, 놓는 위치) 로 물건 옮기기

사용법:
  · 실행하면 로봇팔이 '대기 자세'로 서 있습니다 (자동 실행 X).
  · 화면 오른쪽 패널의 버튼을 누르세요:
      PICK & PLACE (click)  → 큐브를 집어서 파란 목표 위치로 옮김
      RESET cube  (click)   → 큐브를 원래 자리로 되돌림

* 교육용 단순화: KUKA iiwa에는 그리퍼가 없어 '집기'는 큐브를 팔 끝에
  붙였다 떼는 방식(제약, constraint)으로 흉내 냅니다.
* Bullet GUI는 한글 폰트를 지원하지 않아 버튼·화면 글자는 영어입니다.
"""
import pybullet as p
import pybullet_data
import time

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.8)
p.resetDebugVisualizerCamera(cameraDistance=1.6, cameraYaw=50,
                             cameraPitch=-35, cameraTargetPosition=[0.25, 0.25, 0.1])

# ── 씬 구성 ──────────────────────────────────────
PICK_POS  = [0.5, 0.0, 0.05]     # 큐브를 집는 위치
PLACE_POS = [0.0, 0.5, 0.05]     # 큐브를 놓는 위치
HOME_POS  = [0.4, 0.0, 0.5]      # 대기 자세(팔 끝 위치)
END_EFFECTOR = 6                 # 팔 끝(그리퍼) 링크 번호

p.loadURDF("plane.urdf")
arm = p.loadURDF("kuka_iiwa/model.urdf", useFixedBase=True)
cube = p.loadURDF("cube_small.urdf", basePosition=PICK_POS, globalScaling=2.0)
p.changeVisualShape(cube, -1, rgbaColor=[0.9, 0.15, 0.15, 1])   # 빨간 큐브

# 놓을 목표 위치 표시(파란 반투명 판)
target_vis = p.createVisualShape(p.GEOM_BOX, halfExtents=[0.06, 0.06, 0.002],
                                 rgbaColor=[0.2, 0.5, 1.0, 0.6])
p.createMultiBody(baseVisualShapeIndex=target_vis,
                  basePosition=[PLACE_POS[0], PLACE_POS[1], 0.001])

grip_constraint = [None]

def step(n=240):
    for _ in range(n):
        p.stepSimulation()
        time.sleep(1 / 240)

def move_to(pos, hold=240):
    """팔 끝(그리퍼)을 목표 좌표 pos=[x,y,z] 로 이동"""
    angles = p.calculateInverseKinematics(arm, END_EFFECTOR, pos)
    for j in range(len(angles)):
        p.setJointMotorControl2(arm, j, p.POSITION_CONTROL,
                                targetPosition=angles[j], force=200)
    step(hold)

def hold_pose():
    """현재 목표 관절값을 계속 유지(대기 중 팔이 처지지 않게)"""
    p.stepSimulation()

def grip(target_body):
    """팔 끝에 물체를 붙여 '집기'를 흉내"""
    grip_constraint[0] = p.createConstraint(
        arm, END_EFFECTOR, target_body, -1, p.JOINT_FIXED,
        [0, 0, 0], [0, 0, 0.05], [0, 0, 0])

def release():
    """그리퍼 열기(제약 제거) → 물체 놓기"""
    if grip_constraint[0] is not None:
        p.removeConstraint(grip_constraint[0])
        grip_constraint[0] = None
    step(120)

def pick_and_place(pick, place):
    """pick 좌표에서 집어 → place 좌표에 놓기 (3단계 x 2)"""
    print("  ① 물체 위로 이동")
    move_to([pick[0],  pick[1],  pick[2] + 0.20])
    print("  ② 내려가서 집기")
    move_to(pick)
    grip(cube)
    print("  ③ 들어 올리기")
    move_to([pick[0],  pick[1],  pick[2] + 0.25])
    print("  ④ 목적지 위로 이동")
    move_to([place[0], place[1], place[2] + 0.25])
    print("  ⑤ 내려놓기")
    move_to(place)
    release()
    move_to(HOME_POS)             # 대기 자세로 복귀
    print("✔ 완료!  RESET 버튼으로 큐브를 되돌릴 수 있어요.")

def reset_cube():
    if grip_constraint[0] is not None:
        p.removeConstraint(grip_constraint[0]); grip_constraint[0] = None
    p.resetBasePositionAndOrientation(cube, PICK_POS, [0, 0, 0, 1])
    p.resetBaseVelocity(cube, [0, 0, 0], [0, 0, 0])
    move_to(HOME_POS, hold=120)
    print("↺ 큐브를 원래 자리로 되돌렸습니다.")

# ── 버튼 & 안내 (영어) ────────────────────────────
b_run   = p.addUserDebugParameter("PICK & PLACE  (click)", 1, 0, 0)
b_reset = p.addUserDebugParameter("RESET cube  (click)", 1, 0, 0)
p.addUserDebugText("Click 'PICK & PLACE' on the right panel  ->",
                   [0.2, 0.0, 0.9], textColorRGB=[0.1, 0.5, 0.9], textSize=1.2)
run_prev = p.readUserDebugParameter(b_run)
reset_prev = p.readUserDebugParameter(b_reset)

# 시작 시 대기 자세로 이동(자동으로 집지 않음)
move_to(HOME_POS, hold=240)
print("▶ 준비 완료! 오른쪽 'PICK & PLACE' 버튼을 누르면 큐브를 집어 옮깁니다.")
print("  (종료: 창 닫기 또는 Ctrl+C)")

try:
    while True:
        r = p.readUserDebugParameter(b_run)
        if r != run_prev:
            run_prev = r
            print("▶ PICK & PLACE 실행!")
            pick_and_place(PICK_POS, PLACE_POS)

        rs = p.readUserDebugParameter(b_reset)
        if rs != reset_prev:
            reset_prev = rs
            reset_cube()

        hold_pose()               # 대기 중 물리 유지
        time.sleep(1 / 240)
except KeyboardInterrupt:
    pass
finally:
    p.disconnect()
