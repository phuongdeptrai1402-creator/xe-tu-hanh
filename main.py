import time
import threading
import RPi.GPIO as GPIO
import cv2

# Import phần cứng
from hardware import sensor_hcsr04, hx711, mcp3204, ne555, lcd, motor_bts7960
# Import module xử lý cốt lõi
from core.line_tracking import LineTracker

# ==========================================================
# BIẾN TRẠNG THÁI TOÀN CỤC
# ==========================================================
is_running = True # Báo hiệu cho các luồng hoạt động
obstacle_detected = False

# ==========================================================
# LUỒNG 1: XỬ LÝ CẢM BIẾN VÀ LCD (Chạy chậm)
# ==========================================================
def thread_sensor_lcd():
    global is_running, obstacle_detected
    while is_running:
        try:
            dist = sensor_hcsr04.get_distance()
            weight = hx711.get_weight()
            v_bat, percent = mcp3204.get_battery_info()
          
            # Logic cảnh báo va chạm (<20cm)
            if 0 < dist < 20:
                obstacle_detected = True
                ne555.set_alert(True) # Bật còi báo động
                str_status = "Trang thai: CANH BAO!"
            else:
                obstacle_detected = False
                ne555.set_alert(False)
                str_status = "Trang thai: HET PIN!" if percent == 0 else "Trang thai: Hoat dong OK"

            # Cập nhật LCD
            lcd.display_string(f"Pin: {v_bat}V ({percent}%)", lcd.LCD_LINE_1)
            lcd.display_string(f"Vat can: {dist} cm", lcd.LCD_LINE_2)
            lcd.display_string(f"Tai trong: {weight} g", lcd.LCD_LINE_3)
            lcd.display_string(str_status, lcd.LCD_LINE_4)
        except Exception as e:
            print(f"Lỗi đọc cảm biến: {e}")
            
        time.sleep(0.5)

# ==========================================================
# LUỒNG 2: CAMERA AI VÀ QUYẾT ĐỊNH HƯỚNG LÁI (Chạy cực nhanh)
# ==========================================================
def thread_camera_ai():
    global is_running, obstacle_detected
    print("Đang khởi động Camera AI...")
    
    try:
        tracker = LineTracker() 
    except Exception as e:
        print(f"Lỗi khởi tạo Camera: {e}")
        return
        
    # --- THÔNG SỐ CẤU HÌNH ---
    BASE_SPEED = 35 
    K_p = 0.25      
    K_d = 0.4       
    SMOOTHING = 0.5 
    
    last_error = 0
    search_timer = 0
    current_L = 0
    current_R = 0

    while is_running:
        # 1. ĐỌC CAMERA LIÊN TỤC 
        error, qr_data, turn_cmd = tracker.get_deviation()
        
        # 2. KIỂM TRA VẬT CẢN TỪ CẢM BIẾN
        if obstacle_detected:
            motor_bts7960.stop()
            current_L = current_R = 0
            time.sleep(0.1)
            continue # Dừng xe, bỏ qua các bước lái bên dưới
            
        # 3. XỬ LÝ MÃ QR CODE
        if qr_data is not None:
            print(f">>> DA DEN TRAM: {qr_data} <<<")
            motor_bts7960.stop()
            current_L = current_R = 0
            ne555.set_alert(True)
            time.sleep(0.5)
            ne555.set_alert(False)
            time.sleep(5)
            continue 
            
        # 4. XỬ LÝ RẼ GẮT 90 ĐỘ (Pivot Turn)
        if turn_cmd == "TURN_LEFT":
            motor_bts7960.set_speed(0, 45)
            current_L, current_R = 0, 45
            continue
            
        elif turn_cmd == "TURN_RIGHT":
            motor_bts7960.set_speed(45, 0)
            current_L, current_R = 45, 0
            continue
        
        # 5. THUẬT TOÁN LÁI PID (PD) + TÌM VẠCH
        if error is not None:
            search_timer = 0 # Reset bộ đếm tìm vạch
            
            P = error * K_p
            D = (error - last_error) * K_d
            steering = P + D
            
            target_L = max(0, BASE_SPEED + steering)
            target_R = max(0, BASE_SPEED - steering)
            
            current_L = (current_L * SMOOTHING) + (target_L * (1.0 - SMOOTHING))
            current_R = (current_R * SMOOTHING) + (target_R * (1.0 - SMOOTHING))
            
            motor_bts7960.set_speed(current_L, current_R)
            last_error = error 
            
        else:
            # Chế độ xoay tìm kiếm khi mất vạch
            search_timer += 0.03 
            if search_timer < 1.5:
                if last_error < -15:
                    motor_bts7960.set_speed(0, 35)
                    current_L, current_R = 0, 35
                elif last_error > 15:
                    motor_bts7960.set_speed(35, 0)
                    current_L, current_R = 35, 0
                else:
                    motor_bts7960.stop()
                    current_L = current_R = 0
            else:
                motor_bts7960.stop()
                current_L = current_R = 0
            
        time.sleep(0.03)
        
    tracker.release()

# ==========================================================
# KHỐI KHỞI CHẠY CHÍNH
# ==========================================================
def main():
    global is_running
    print("Đang khởi động phần cứng...")
    
    # Kích hoạt các cảm biến & Động cơ
    sensor_hcsr04.setup()
    hx711.setup()
    mcp3204.setup()
    ne555.setup()
    lcd.setup()
    motor_bts7960.setup() 
    
    lcd.display_string("--- HE THONG AGV ---", lcd.LCD_LINE_1)
    hx711.tare(samples=15)
    lcd.clear()
    
    # Khởi tạo và chạy 2 luồng song song
    t1 = threading.Thread(target=thread_sensor_lcd)
    t2 = threading.Thread(target=thread_camera_ai)
    
    t1.start()
    t2.start()
    
    try:
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nNhận lệnh tắt hệ thống (Ctrl+C)...")
        is_running = False
        
        t1.join()
        t2.join()
        
    finally:
        print("Đang dọn dẹp trạng thái phần cứng...")
        try: motor_bts7960.stop()
        except Exception: pass
        try: ne555.set_alert(False)
        except Exception: pass
        try:
            lcd.clear()
            mcp3204.cleanup()
        except Exception: pass
        q
        GPIO.cleanup()
        print("Đã ngắt kết nối an toàn.")

if __name__ == '__main__':
    main()