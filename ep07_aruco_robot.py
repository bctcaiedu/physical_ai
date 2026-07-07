"""
7회차 "본 대로 집어!" - ArUco 마커 인식 + 로봇팔 연동
------------------------------------------------------------------
실행:  python ep07_aruco_robot.py     # 웹캠으로 ArUco 마커 위치 추정

배우는 것:
  1) OpenCV ArUco 마커로 물체의 3D 위치(포즈) 추정
  2) 카메라 좌표 → 로봇 좌표 변환(캘리브레이션 개념)
  3) 변환한 좌표를 픽 앤 플레이스로 전달하는 흐름

* 마커 만들기: https://chev.me/arucogen  (딕셔너리 4x4_50, 아무 ID)
* 카메라 보정값(camera_matrix, dist)은 예시값입니다. 실제로는 체스보드로
  보정한 값을 사용하세요.
"""
import cv2
import numpy as np

# ── 카메라 보정값 (예시 — 실제 카메라 보정으로 대체) ──
camera_matrix = np.array([[600, 0, 320],
                          [0, 600, 240],
                          [0,   0,   1]], dtype=float)
dist_coeffs = np.zeros(5)
MARKER_LENGTH = 0.04  # 마커 한 변 길이(m)

# ── 카메라→로봇 좌표 변환 (예시: 미리 맞춰 둔 오프셋) ──
def camera_to_robot(tvec):
    """카메라 기준 위치 tvec[x,y,z] → 로봇 기준 좌표로 변환"""
    offset = np.array([0.30, 0.00, 0.00])   # 예시 오프셋 (보정 결과로 대체)
    x, y, z = tvec
    return [float(z + offset[0]), float(-x + offset[1]), float(-y + offset[2])]

def run_pick(robot_pos):
    """실제로는 ep05의 pick_and_place(robot_pos, 목적지)를 호출.
       여기서는 좌표만 출력 (로봇 연결 없이 흐름 확인용)."""
    print(f"  → 로봇 좌표 {['%.3f'%v for v in robot_pos]} 로 이동해 집기!")

aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
params = cv2.aruco.DetectorParameters()
detector = cv2.aruco.ArucoDetector(aruco_dict, params)

cap = cv2.VideoCapture(0)
print("▶ 마커를 카메라에 비춰 보세요. (종료: q)")
while True:
    ok, frame = cap.read()
    if not ok:
        break
    corners, ids, _ = detector.detectMarkers(frame)
    if ids is not None:
        # 마커의 3D 포즈(위치 tvec, 회전 rvec) 추정
        rvecs, tvecs, _ = cv2.aruco.estimatePoseSingleMarkers(
            corners, MARKER_LENGTH, camera_matrix, dist_coeffs)
        cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        for i in range(len(ids)):
            tvec = tvecs[i][0]                       # 카메라 기준 위치
            robot_pos = camera_to_robot(tvec)        # 로봇 기준으로 변환
            cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs,
                              rvecs[i], tvecs[i], 0.03)
            print(f"마커 {int(ids[i][0])}: 카메라좌표 {['%.2f'%v for v in tvec]}")
            run_pick(robot_pos)
    cv2.imshow("ArUco pose - press q to quit", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
cap.release()
cv2.destroyAllWindows()
