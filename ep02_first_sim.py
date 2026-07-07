"""
2회차 "준비물 챙기기" - 시뮬레이터 첫 실행 & 샘플 로봇 불러오기
------------------------------------------------------------------
실행:  python ep02_first_sim.py

배우는 것:
  1) PyBullet 시뮬레이터(GUI) 열기
  2) 바닥과 샘플 로봇 불러오기
  3) 중력을 켜고 로봇이 떨어지는 모습 관찰하기
"""
import pybullet as p
import pybullet_data
import time

# 1) 시뮬레이터 GUI 연결
p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())  # 기본 샘플 모델 경로

# 2) 중력 설정 (지구: -9.8)  ← 이 값을 0으로 바꿔보세요! (무중력 실험)
p.setGravity(0, 0, -9.8)

# 3) 바닥과 샘플 로봇 불러오기
plane = p.loadURDF("plane.urdf")
robot = p.loadURDF("r2d2.urdf", basePosition=[0, 0, 1])  # 공중(z=1)에서 시작

print("▶ 마우스 휠: 확대/축소,  드래그: 시점 회전")
print("▶ 중력에 의해 로봇이 바닥으로 내려앉는 것을 관찰하세요.")

# 4) 시뮬레이션 루프 (창을 닫을 때까지 물리 계산 진행)
try:
    while True:
        p.stepSimulation()
        time.sleep(1 / 240)  # 240Hz
except KeyboardInterrupt:
    pass
finally:
    p.disconnect()
