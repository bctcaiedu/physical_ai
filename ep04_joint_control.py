"""
4회차 "로봇 팔아, 움직여!" - 관절 하나씩 제어하기
------------------------------------------------------------------
실행:  python ep04_joint_control.py

배우는 것:
  1) 슬라이더로 로봇팔 관절을 실시간 제어
  2) 목표 각도(도)를 입력해 원하는 자세 만들기
  3) 도(°) → 라디안 자동 변환 (np.deg2rad)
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

num_joints = p.getNumJoints(arm)
print(f"▶ 이 로봇팔의 관절 수: {num_joints}개")

# ── 방법 A) 슬라이더로 관절 제어 ─────────────────
#  화면 오른쪽 슬라이더를 드래그하면 관절이 실시간으로 움직입니다.
sliders = []
for j in range(num_joints):
    s = p.addUserDebugParameter(f"joint{j}", -3.14, 3.14, 0)
    sliders.append(s)

# ── 방법 B) 목표 각도(도) 입력으로 포즈 만들기 ────
#  아래 리스트 값을 바꾸면 특정 자세를 만들 수 있습니다.
#  (슬라이더를 모두 0에 두면 이 목표 자세로 이동합니다)
target_deg = [30, -45, 0, 60, 0, -30, 0]           # 관절별 목표 각도(도)
target_rad = np.deg2rad(target_deg[:num_joints])   # 라디안으로 자동 변환

print("▶ 슬라이더를 움직여 직접 제어하거나,")
print("  슬라이더를 0에 두면 target_deg 자세로 이동합니다.")

try:
    while True:
        for j in range(num_joints):
            val = p.readUserDebugParameter(sliders[j])
            # 슬라이더가 0이면 목표 각도 사용, 아니면 슬라이더 값 사용
            angle = target_rad[j] if abs(val) < 1e-4 else val
            p.setJointMotorControl2(arm, j, p.POSITION_CONTROL, targetPosition=angle)
        p.stepSimulation()
        time.sleep(1 / 240)
except KeyboardInterrupt:
    pass
finally:
    p.disconnect()
