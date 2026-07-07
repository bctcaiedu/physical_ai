"""
6회차 "로봇 눈 달아주기" - YOLOv8로 물체 인식하기
------------------------------------------------------------------
실행:
   python ep06_yolo_detect.py photo.jpg     # ① 이미지 파일 탐지
   python ep06_yolo_detect.py               # ② 웹캠 실시간 탐지
                                            #    (웹캠 없으면 샘플 이미지 자동 사용)

배우는 것:
  1) 미리 학습된 YOLOv8 모델 불러오기 (직접 학습 X)
  2) 이미지 / 웹캠 영상에서 물체 탐지 (상자 + 이름표)
  3) 결과에서 클래스 / 좌표 / 신뢰도 읽기

특징:
  - 웹캠 실행 중 터미널에 '초당 프레임(FPS) + 탐지 개수'를 계속 표시(=살아있음 확인)
  - 영상 창 표시와 동시에 webcam_out.mp4 로 결과 영상 저장
  - 종료: 영상 창에서 q  (또는 터미널에서 Ctrl+C)
"""
import sys
import time
from ultralytics import YOLO

# 미리 학습된 가장 가벼운 모델(nano). 처음 실행 시 자동 다운로드됩니다.
model = YOLO("yolov8n.pt")

# 카메라가 없을 때 사용할 샘플 이미지 (인터넷 되면 자동 다운로드됨)
SAMPLE_IMAGE = "https://ultralytics.com/images/bus.jpg"


def print_results(result):
    """탐지 결과에서 3가지 정보 출력: 무엇 / 어디 / 얼마나 확신"""
    if len(result.boxes) == 0:
        print("  (탐지된 물체가 없습니다)")
    for box in result.boxes:
        cls_id = int(box.cls[0])
        name = model.names[cls_id]                 # 무엇 (클래스)
        xyxy = box.xyxy[0].tolist()                # 어디 (상자 좌표)
        conf = float(box.conf[0])                  # 얼마나 확신 (신뢰도)
        print(f"  - {name:12s} 신뢰도 {conf*100:4.1f}%  위치 {[round(v) for v in xyxy]}")


def detect_image(img_path):
    print(f"▶ 이미지 탐지: {img_path}")
    results = model(img_path)
    print_results(results[0])
    save_dir = results[0].save()      # 결과 이미지를 파일로 저장
    print(f"✔ 상자·이름표가 그려진 결과 이미지 저장됨: {save_dir}")
    try:
        results[0].show()             # GUI가 되면 창으로도 표시
    except Exception:
        pass


def open_camera():
    """여러 카메라 번호와 백엔드를 시도해 열리는 카메라를 반환. 없으면 None."""
    import cv2
    import platform
    if platform.system() == "Windows":
        backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
    else:
        backends = [cv2.CAP_ANY]
    for index in range(3):          # 0, 1, 2번 카메라
        for backend in backends:
            cap = cv2.VideoCapture(index, backend)
            if cap.isOpened():
                ok, _ = cap.read()  # 실제로 프레임이 들어오는지 확인
                if ok:
                    print(f"✔ 카메라 열림 (index={index})")
                    return cap
            cap.release()
    return None


def detect_webcam():
    import cv2
    cap = open_camera()
    if cap is None:
        print("⚠ 웹캠을 열 수 없습니다.")
        print("  확인: ① Windows '카메라' 앱에서 영상이 나오는지")
        print("        ② 설정 > 개인정보 > 카메라 > '데스크톱 앱이 카메라 액세스' 켜기")
        print("        ③ Zoom/Teams 등 다른 앱이 카메라를 쓰고 있지 않은지")
        print("→ 지금은 대신 샘플 이미지로 탐지를 진행합니다.\n")
        detect_image(SAMPLE_IMAGE)
        return

    # 결과 영상 저장 준비
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
    writer = cv2.VideoWriter("webcam_out.mp4",
                             cv2.VideoWriter_fourcc(*"mp4v"), 15, (w, h))

    print("▶ 웹캠 실시간 탐지 시작")
    print("  종료: 영상 창을 클릭하고 q  (또는 이 터미널에서 Ctrl+C)")
    print("  ※ 터미널에 아래 상태가 계속 갱신되면 정상 동작 중입니다.\n")

    frames, t0 = 0, time.time()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("프레임을 읽지 못했습니다. 종료합니다.")
                break

            results = model(frame, verbose=False)
            annotated = results[0].plot()          # 상자 + 이름표 그리기
            n_obj = len(results[0].boxes)

            writer.write(annotated)                # 영상 파일로 저장
            try:
                cv2.imshow("YOLOv8 - press q to quit", annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            except Exception:
                pass  # GUI를 못 쓰는 환경이면 파일 저장만 계속

            # 1초마다 터미널에 상태 표시 (살아있음 확인)
            frames += 1
            if time.time() - t0 >= 1.0:
                fps = frames / (time.time() - t0)
                print(f"  ● 동작 중 | FPS {fps:4.1f} | 이번 프레임 탐지 {n_obj}개", flush=True)
                frames, t0 = 0, time.time()
    except KeyboardInterrupt:
        print("\n사용자 종료(Ctrl+C)")
    finally:
        cap.release()
        writer.release()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass
        print("✔ 결과 영상 저장됨: webcam_out.mp4")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        detect_image(sys.argv[1])   # ① 이미지 파일 탐지
    else:
        detect_webcam()             # ② 웹캠 탐지 (실패 시 샘플 이미지)
