import cv2
import numpy as np
from picamera2 import Picamera2
from core.qr_reader import scan_qr 

class LineTracker:
    def __init__(self):
        print("Khoi tao Picamera2...")
        self.picam2 = Picamera2()
        config = self.picam2.create_video_configuration(main={"size": (640, 480)})
        self.picam2.configure(config)
        self.picam2.start()
        print("Camera da san sang.")

    def get_deviation(self):
        try:
            frame = self.picam2.capture_array()
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            qr_data = scan_qr(frame)
            
            # Khung hình bao quát (Ví dụ: từ Y=150 đến đáy)
            roi = frame[150:480, 0:640] 
            roi_h, roi_w = roi.shape[:2]
            
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (5, 5), 0)
            _, thresh = cv2.threshold(blur, 60, 255, cv2.THRESH_BINARY_INV)
            
            contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            
            error = None
            turn_cmd = None 
            
            if len(contours) > 0:
                # Tìm vạch đen lớn nhất trong toàn bộ tầm nhìn
                c_main = max(contours, key=cv2.contourArea)
                if cv2.contourArea(c_main) > 300:
                    x, y, w, h = cv2.boundingRect(c_main)
                    
                    # 1. MẮT NHÌN XA: Phát hiện góc rẽ 90 độ từ sớm
                    if w > 120 and w > (h * 1.5):
                        if (x + w/2) < 320:
                            turn_cmd = "TURN_LEFT"
                            cv2.putText(roi, "RE TRAI 90 DO!", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)
                        else:
                            turn_cmd = "TURN_RIGHT"
                            cv2.putText(roi, "RE PHAI 90 DO!", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)
                            
                    cv2.rectangle(roi, (x, y), (x+w, y+h), (0, 255, 0), 2)

            # ==========================================
            # 2. CHÂN BƯỚC GẦN: Chỉ lấy dải 80 pixel sát mũi xe để bẻ lái
            # ==========================================
            drive_band_height = 80 # Độ dày của vùng lấy tâm lái
            drive_band = thresh[roi_h - drive_band_height : roi_h, :] 
            drive_contours, _ = cv2.findContours(drive_band, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            
            if len(drive_contours) > 0:
                c_drive = max(drive_contours, key=cv2.contourArea)
                M = cv2.moments(c_drive)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy_drive = int(M["m01"] / M["m00"])
                    error = cx - 320
                    
                    # Vẽ tâm bẻ lái và mũi tên
                    real_cy = (roi_h - drive_band_height) + cy_drive
                    cv2.circle(roi, (cx, real_cy), 5, (0, 0, 255), -1) 
                    
                    car_x = 320
                    car_y = roi_h
                    cv2.arrowedLine(roi, (car_x, car_y), (cx, real_cy), (255, 255, 0), 3, tipLength=0.2)
                    cv2.putText(roi, f"Sai lech: {error}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            
            # Vẽ đường giới hạn vùng bẻ lái trên màn hình để dễ quan sát
            cv2.line(roi, (0, roi_h - drive_band_height), (640, roi_h - drive_band_height), (255, 0, 255), 2)
            
            if error is None:
                cv2.putText(roi, "Mat Line!", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            cv2.imshow("Camera Toan Canh", frame)
            cv2.waitKey(1) 

            return error, qr_data, turn_cmd
            
        except Exception as e:
            print(f"Loi Frame: {e}")
            return None, None, None

    def release(self):
        self.picam2.stop()
        cv2.destroyAllWindows()