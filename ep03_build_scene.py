"""
3회차 "가상 세계에 로봇 세우기" - 씬 구성 & 물리 설정 실험 (인터랙티브)
------------------------------------------------------------------
실행:  python ep03_build_scene.py

배우는 것:
  1) 바닥 + 테이블 + 큐브 + 로봇팔 배치하기 (loadURDF)
  2) 3D 좌표(x, y, z)로 위치 지정하기
  3) 중력 / 마찰 / 질량을 '슬라이더'로 바꿔가며 실시간 실험하기

화면 오른쪽 슬라이더/버튼으로 직접 조작하세요 (코드 수정·재실행 불필요!):
  · gravity : 지구(-9.8) ↔ 달(-1.6) ↔ 무중력(0)
  · friction: 높이면 안 미끄러지고, 낮추면 주르륵
  · mass    : 크면 묵직하게, 작으면 가볍게
  · DROP cube (버튼) : 큐브를 공중에서 다시 낙하
  · PUSH cube (버튼) : 큐브를 옆으로 밀어 마찰 효과 체감
     └ 마찰을 0.02로 낮추고 PUSH → 멀리 미끄러짐 /
       마찰을 1.0으로 높이고 PUSH → 거의 안 움직임

※ PyBullet 화면(Bullet GUI)은 한글 폰트를 지원하지 않아, 버튼·화면 글자는
  영어로 표기했습니다. (터미널 안내문은 한글로 출력됩니다)
"""
import pybullet as p
import pybullet_data
import numpy as np
import time

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.resetDebugVisualizerCamera(cameraDistance=1.6, cameraYaw=50,
                             cameraPitch=-30, cameraTargetPosition=[0.4, 0, 0.4])

# ── 씬 구성 ──────────────────────────────────────
CUBE_START = [0.5, 0.0, 1.2]                         # 공중에서 낙하 시작
plane = p.loadURDF("plane.urdf")
table = p.loadURDF("table/table.urdf", basePosition=[0.5, 0.0, 0.0])
cube  = p.loadURDF("cube_small.urdf", basePosition=CUBE_START, globalScaling=3.0)
arm   = p.loadURDF("kuka_iiwa/model.urdf", basePosition=[0.0, 0.0, 0.0], useFixedBase=True)
p.changeVisualShape(cube, -1, rgbaColor=[0.9, 0.15, 0.15, 1])   # 빨간 큐브

# ── 슬라이더 & 버튼 (라벨은 영어: Bullet GUI 한글 미지원) ──
s_grav = p.addUserDebugParameter("gravity", -15.0, 0.0, -9.8)
s_fric = p.addUserDebugParameter("friction", 0.0, 1.0, 0.5)
s_mass = p.addUserDebugParameter("mass", 0.05, 5.0, 1.0)
b_drop = p.addUserDebugParameter("DROP cube (click)", 1, 0, 0)   # 버튼처럼 동작
b_push = p.addUserDebugParameter("PUSH cube ->  (click)", 1, 0, 0)

# 로봇팔 용도 안내(영어)
p.addUserDebugText("Robot arm  (you will CONTROL it in Lesson 4-5)",
                   [-0.1, 0.0, 1.25], textColorRGB=[0.1, 0.6, 0.9], textSize=1.1)

drop_prev = p.readUserDebugParameter(b_drop)
push_prev = p.readUserDebugParameter(b_push)
num_joints = p.getNumJoints(arm)
hud = -1

print("▶ 오른쪽 슬라이더/버튼으로 실시간 실험하세요! (종료: 창 닫기 또는 Ctrl+C)")
print("  실험 팁:")
print("   ① friction 을 0.02 로 낮추고 PUSH  → 큐브가 멀리 주르륵 미끄러짐")
print("   ② friction 을 1.0 으로 높이고 PUSH  → 큐브가 거의 안 움직임")
print("   ③ gravity 를 0 으로 두고 DROP        → 큐브가 공중에 둥둥")

try:
    t = 0.0
    while True:
        # 1) 슬라이더 → 물리 실시간 반영
        g = p.readUserDebugParameter(s_grav)
        fr = p.readUserDebugParameter(s_fric)
        ms = p.readUserDebugParameter(s_mass)
        p.setGravity(0, 0, g)
        p.changeDynamics(cube, -1, lateralFriction=fr, mass=ms)

        # 2) DROP 버튼: 큐브를 공중으로 리셋해 다시 낙하
        d = p.readUserDebugParameter(b_drop)
        if d != drop_prev:
            drop_prev = d
            p.resetBasePositionAndOrientation(cube, CUBE_START, [0, 0, 0, 1])
            p.resetBaseVelocity(cube, [0, 0, 0], [0, 0, 0])

        # 3) PUSH 버튼: 큐브에 옆방향 '속도'를 직접 부여(확실하게 미끄러짐)
        pu = p.readUserDebugParameter(b_push)
        if pu != push_prev:
            push_prev = pu
            p.resetBaseVelocity(cube, linearVelocity=[3.0, 0, 0])   # +x 방향으로 발사

        # 4) 로봇팔을 천천히 흔들어 '제어 가능한 로봇'임을 시연
        wave = 0.5 * np.sin(t)
        for j in range(min(3, num_joints)):
            p.setJointMotorControl2(arm, j, p.POSITION_CONTROL,
                                    targetPosition=wave * (1 - j * 0.3))

        # 5) 현재 설정값을 화면 상단에 표시(영어)
        hud = p.addUserDebugText(
            f"gravity={g:5.1f}   friction={fr:4.2f}   mass={ms:4.2f}",
            [0.0, 0.0, 1.55], textColorRGB=[0.15, 0.15, 0.15], textSize=1.3,
            replaceItemUniqueId=hud)

        p.stepSimulation()
        time.sleep(1 / 240)
        t += 1 / 120
except KeyboardInterrupt:
    pass
finally:
    p.disconnect()
