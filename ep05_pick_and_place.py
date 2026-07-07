"""
5회차 "물건을 집어 옮겨라" - 로봇팔로 간단 픽 앤 플레이스
------------------------------------------------------------------
실행:  python ep05_pick_and_place.py

배우는 것:
  1) 역기구학(calculateInverseKinematics)으로 목표 좌표 → 관절 각도
  2) move_to() 로 그리퍼(팔 끝)를 목표 좌표로 이동
  3) pick_and_place(집는 위치, 놓는 위치) 로 물건 옮기기

* 교육용 단순화: KUKA iiwa에는 그리퍼가 없어 '집기'는 큐브를 팔 끝에
  붙였다 떼는 방식(제약, constraint)으로 흉내 냅니다.
"""
import pybullet as p
import pybullet_data
import numpy as np
import time

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.8)

p.loadURDF("plane.urdf")
arm = p.loadURDF("kuka_iiwa/model.urdf", useFixedBase=True)
cube = p.loadURDF("cube_small.urdf", basePosition=[0.5, 0.0, 0.05])
END_EFFECTOR = 6  # 팔 끝(그리퍼) 링크 번호

def step(n=240):
    for _ in range(n):
        p.stepSimulation()
        time.sleep(1 / 240)

def move_to(pos):
    """팔 끝(그리퍼)을 목표 좌표 pos=[x,y,z] 로 이동"""
    angles = p.calculateInverseKinematics(arm, END_EFFECTOR, pos)
    for j in range(len(angles)):
        p.setJointMotorControl2(arm, j, p.POSITION_CONTROL, targetPosition=angles[j], force=200)
    step(240)

grip_constraint = [None]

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
    move_to([pick[0],  pick[1],  pick[2] + 0.20])   # ① 물체 위로
    move_to(pick)                                    # ② 내려가서
    grip(cube)                                       #    집기
    move_to([pick[0],  pick[1],  pick[2] + 0.25])   # ③ 들어올리기
    move_to([place[0], place[1], place[2] + 0.25])  # 목적지 위로 이동
    move_to(place)                                   # 내려놓을 위치로
    release()                                        # 놓기

print("▶ 큐브를 (0.5,0,0.05) 에서 집어 (0.0,0.5,0.05) 로 옮깁니다.")
move_to([0.5, 0.0, 0.4])                 # 시작 자세
pick_and_place([0.5, 0.0, 0.05], [0.0, 0.5, 0.05])
print("✅ 완료! 창을 닫으려면 Ctrl+C")

try:
    while True:
        step(240)
except KeyboardInterrupt:
    pass
finally:
    p.disconnect()
