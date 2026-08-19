"""
7회차 "본 대로 집어!" - ArUco 마커 인식 + 로봇팔 연동
------------------------------------------------------------------
실행:  python ep07_aruco_robot.py     # 웹캠으로 ArUco 마커 위치 추정

배우는 것:
  1) OpenCV ArUco 마커로 물체의 3D 위치(포즈) 추정
  2) 카메라 좌표 → 로봇 좌표 변환(캘리브레이션 개념)
  3) 변환한 좌표를 픽 앤 플레이스로 전달하는 흐름

* 마커 만들기: 같은 폴더의 aruco_마커/aruco_id0.png 를 인쇄
  (또는 https://chev.me/arucogen  딕셔너리 4x4_50, ID 0)
* 카메라 보정값(camera_matrix, dist)은 예시값입니다. 실제로는 체스보드로
  보정한 값을 사용하세요.

※ OpenCV 4.7+ / 5.x 호환:
  옛 함수 estimatePoseSingleMarkers() 가 삭제되어, solvePnP() 로 포즈를
  직접 계산합니다. (아래 estimate_pose 함수)
※ 웹캠은 Windows에서 실행하세요. WSL은 웹캠 접근이 불가합니다.
"""
import os
os.environ.setdefault("OPENCV_LOG_LEVEL", "SILENT")   # 카메라 경고 억제
import cv2
import numpy as np

# ── 카메라 보정값 (예시 — 실제 카메라 보정으로 대체) ──
camera_matrix = np.array([[600, 0, 320],
                          [0, 600, 240],
                          [0,   0,   1]], dtype=float)
dist_coeffs = np.zeros(5)
MARKER_LENGTH = 0.04  # 마커 한 변 길이(m) — 실제 인쇄물과 맞추세요


def is_wsl():
    try:
        with open("/proc/version") as f:
            return "microsoft" in f.read().lower()
    except Exception:
        return False


def estimate_pose(corners, marker_length, cmtx, dist):
    """OpenCV 4.7+ 대응: solvePnP로 각 마커의 위치(tvec)/회전(rvec) 계산.
       (삭제된 estimatePoseSingleMarkers 대체)"""
    L = marker_length / 2.0
    obj = np.array([[-L,  L, 0], [ L,  L, 0],
                    [ L, -L, 0], [-L, -L, 0]], dtype=np.float32)  # 마커 코너 3D 좌표
    rvecs, tvecs = [], []
    for c in corners:
        ok, rvec, tvec = cv2.solvePnP(obj, c[0], cmtx, dist,
                                      flags=cv2.SOLVEPNP_IPPE_SQUARE)
        rvecs.append(rvec); tvecs.append(tvec)
    return rvecs, tvecs


def camera_to_robot(tvec):
    """카메라 기준 위치 tvec[x,y,z] → 로봇 기준 좌표로 변환(예시 오프셋)"""
    offset = np.array([0.30, 0.00, 0.00])   # 예시 (실제는 캘리브레이션 결과)
    x, y, z = float(tvec[0]), float(tvec[1]), float(tvec[2])
    return [z + offset[0], -x + offset[1], -y + offset[2]]


def run_pick(robot_pos):
    """실제로는 ep05의 pick_and_place(robot_pos, 목적지)를 호출.
       여기서는 좌표만 출력(로봇 연결 없이 흐름 확인용)."""
    print(f"  → 로봇 좌표 {['%.3f' % v for v in robot_pos]} 로 이동해 집기!")


def open_camera():
    import platform
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY] if platform.system() == "Windows" else [cv2.CAP_ANY]
    for index in range(3):
        for backend in backends:
            cap = cv2.VideoCapture(index, backend)
            if cap.isOpened():
                ok, _ = cap.read()
                if ok:
                    print(f"✔ 카메라 열림 (index={index})")
                    return cap
            cap.release()
    return None


def main():
    if is_wsl():
        print("ℹ WSL 환경 — 웹캠 접근이 불가합니다. Windows에서 실행하세요.")
        return

    cv2.setLogLevel(0)
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    params = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(aruco_dict, params)

    cap = open_camera()
    if cap is None:
        print("⚠ 웹캠을 열 수 없습니다. Windows 카메라 권한/연결을 확인하세요.")
        return

    print("▶ 마커를 카메라에 비춰 보세요. (종료: 영상 창에서 q)")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        corners, ids, _ = detector.detectMarkers(frame)
        if ids is not None:
            rvecs, tvecs = estimate_pose(corners, MARKER_LENGTH, camera_matrix, dist_coeffs)
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
            for i in range(len(ids)):
                tvec = tvecs[i].flatten()
                robot_pos = camera_to_robot(tvec)
                cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs,
                                  rvecs[i], tvecs[i], 0.03)
                print(f"마커 {int(ids[i][0])}: 카메라좌표 {['%.2f' % v for v in tvec]}")
                run_pick(robot_pos)
        cv2.imshow("ArUco pose - press q to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
