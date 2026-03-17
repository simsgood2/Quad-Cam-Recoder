import cv2
import numpy as np
import datetime

cap1 = cv2.VideoCapture('rtsp://210.99.70.120:1935/live/cctv001.stream')
cap2 = cv2.VideoCapture('rtsp://210.99.70.120:1935/live/cctv002.stream')
cap3 = cv2.VideoCapture('rtsp://210.99.70.120:1935/live/cctv003.stream')
cap4 = cv2.VideoCapture('rtsp://210.99.70.120:1935/live/cctv004.stream')

if not cap1.isOpened(): print("1번 카메라를 열 수 없습니다.")
if not cap2.isOpened(): print("2번 카메라를 열 수 없습니다.")
if not cap3.isOpened(): print("3번 카메라를 열 수 없습니다.")
if not cap4.isOpened(): print("4번 카메라를 열 수 없습니다.")

if not (cap1.isOpened() and cap2.isOpened() and cap3.isOpened() and cap4.isOpened()):
    print("CCTV 연결 문제로 프로그램을 종료합니다.")
    exit()

view_mode = 0          
is_recording = False   
out = None             

print("프로그램이 시작되었습니다.")
print("[Space]: 녹화 시작/중지 | [0]: 4분할 화면 | [1~4]: 화면 확대 | [ESC]: 종료")

while True:
    ret1, frame1 = cap1.read()
    ret2, frame2 = cap2.read()
    ret3, frame3 = cap3.read()
    ret4, frame4 = cap4.read()
    if not (ret1 and ret2 and ret3 and ret4):
        print("프레임을 읽을 수 없습니다.")
        break

    
    # (가로 640, 세로 360)
    f1 = cv2.resize(frame1, (640, 360))
    f2 = cv2.resize(frame2, (640, 360))
    f3 = cv2.resize(frame3, (640, 360))
    f4 = cv2.resize(frame4, (640, 360))

    # (크기: 1280 x 720)
    top_row = np.hstack((f1, f2))
    bottom_row = np.hstack((f3, f4))
    grid_frame = np.vstack((top_row, bottom_row))

    # (1280x720 해상도 유지)
    if view_mode == 0:
        display_frame = grid_frame
    elif view_mode == 1:
        display_frame = cv2.resize(f1, (1280, 720))
    elif view_mode == 2:
        display_frame = cv2.resize(f2, (1280, 720))
    elif view_mode == 3:
        display_frame = cv2.resize(f3, (1280, 720))
    elif view_mode == 4:
        display_frame = cv2.resize(f4, (1280, 720))

    # 녹화 모드(Record mode)
    if is_recording:
        if out is not None:
            out.write(display_frame)
        
        cv2.circle(display_frame, (1200, 50), 20, (0, 0, 255), -1)

    # 화면에 최종 출력
    cv2.imshow('Smart CCTV Monitor', display_frame)

    # 키보드 입력 처리
    key = cv2.waitKey(1) & 0xFF

    if key == 27: # ESC 키로 종료
        break
    
    elif key == ord(' '): # 스페이스바(Space)
        is_recording = not is_recording 
        
        if is_recording:
            now_time = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"output_{now_time}.avi"

            # 녹화 시작: 코덱(XVID), FPS(20.0), 화면크기(1280x720) 
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            out = cv2.VideoWriter(filename, fourcc, 20.0, (1280, 720))
            print(f"녹화가 시작되었습니다.(저장 파일명: {filename})")
        else:
            # 녹화 중지: 파일 안전하게 닫기
            if out is not None:
                out.release()
                out = None
            print("녹화가 중지되었습니다.")

    # 숫자 키로 화면 모드 전환
    elif key == ord('0'):
        view_mode = 0
    elif key == ord('1'):
        view_mode = 1
    elif key == ord('2'):
        view_mode = 2
    elif key == ord('3'):
        view_mode = 3
    elif key == ord('4'):
        view_mode = 4

# 메모리 정리
cap1.release()
cap2.release()
cap3.release()
cap4.release()

if out is not None:
    out.release()

cv2.destroyAllWindows()