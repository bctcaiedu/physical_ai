"""
3회차 "가상 세계에 로봇 세우기" - 씬 구성 & 물리 설정 실험
------------------------------------------------------------------
실행:  python ep03_build_scene.py

배우는 것:
  1) 바닥 + 테이블 + 큐브 + 로봇팔 배치하기 (loadURDF)
  2) 3D 좌표(x, y, z)로 위치 지정하기
  3) 중력 / 마찰 / 질량을 바꿔보며 실험하기
"""
import pybullet as p
import pybullet_data
import time

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())

# ── 물리 실험 ① 중력 ─────────────────────────────
#  지구(-9.8) / 달(-1.6) / 무중력(0) 으로 바꿔보세요!
p.setGravity(0, 0, -9.8)

# ── 씬 구성: 무대에 소품 배치 ────────────────────
plane = p.loadURDF("plane.urdf")
table = p.loadURDF("table/table.urdf", basePosition=[0.5, 0.0, 0.0])
cube  = p.loadURDF("cube_small.urdf", basePosition=[0.5, 0.0, 0.70])  # 테이블 위
arm   = p.loadURDF("kuka_iiwa/model.urdf", basePosition=[0.0, 0.0, 0.0], useFixedBase=True)

# ── 물리 실험 ② 마찰 ─────────────────────────────
#  lateralFriction 값을 크게(1.0) / 작게(0.01) 바꿔보세요!
p.changeDynamics(cube, -1, lateralFriction=0.8)

# ── 물리 실험 ③ 질량 ─────────────────────────────
#  mass 값을 크게(5.0) / 작게(0.05) 바꿔보세요!
p.changeDynamics(cube, -1, mass=0.2)

print("▶ 코드 상단의 setGravity / changeDynamics 값을 바꿔 다시 실행해 보세요.")
print("  - 중력 0  → 큐브가 둥둥")
print("  - 마찰 낮춤 → 큐브가 주르륵")
print("  - 질량 큼  → 큐브가 묵직하게")

try:
    while True:
        p.stepSimulation()
        time.sleep(1 / 240)
except KeyboardInterrupt:
    pass
finally:
    p.disconnect()
