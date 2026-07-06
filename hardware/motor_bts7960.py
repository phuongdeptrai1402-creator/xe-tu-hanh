import RPi.GPIO as GPIO
import config  # File cấu hình chân của bạn

# ==========================================
# KHỞI TẠO BIẾN TOÀN CỤC CHO PWM
# ==========================================
pwm_L_fwd = None
pwm_L_rev = None
pwm_R_fwd = None
pwm_R_rev = None

def setup():
    """Khởi tạo chân PWM cho động cơ"""
    global pwm_L_fwd, pwm_L_rev, pwm_R_fwd, pwm_R_rev
    
    # 1. KHAI BÁO CHUẨN CHÂN (Sửa lỗi RuntimeError)
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BCM)
    
    # Cấu hình các chân điều khiển động cơ là OUTPUT
    motor_pins = [config.EN_PIN, config.L_FWD, config.L_REV, config.R_FWD, config.R_REV]
    GPIO.setup(motor_pins, GPIO.OUT)
    GPIO.output(motor_pins, GPIO.LOW)
    
    # Bật nguồn Driver (Chân EN)
    GPIO.output(config.EN_PIN, GPIO.HIGH)
    
    # 2. CẤU HÌNH TẦN SỐ PWM 1000Hz (Chống rít)
    pwm_L_fwd = GPIO.PWM(config.L_FWD, 1000)
    pwm_L_rev = GPIO.PWM(config.L_REV, 1000)
    pwm_R_fwd = GPIO.PWM(config.R_FWD, 1000)
    pwm_R_rev = GPIO.PWM(config.R_REV, 1000)
    
    # Bắt đầu xuất xung PWM với duty cycle = 0 (Đứng yên)
    pwm_L_fwd.start(0)
    pwm_L_rev.start(0)
    pwm_R_fwd.start(0)
    pwm_R_rev.start(0)

def set_speed(left_speed, right_speed):
    """
    Điều khiển 2 bánh xe. 
    - Giá trị từ -100 đến 100.
    - Số dương: Tiến | Số âm: Lùi.
    """
    # 1. ĐẢM BẢO BẬT LẠI NGUỒN CHO DRIVER (Khắc phục lỗi không đi tiếp)
    GPIO.output(config.EN_PIN, GPIO.HIGH)

    # 2. Ép kiểu và giới hạn tốc độ an toàn để tránh crash PWM
    left_speed = max(-100, min(100, left_speed))
    right_speed = max(-100, min(100, right_speed))
    
    # 3. ĐIỀU KHIỂN BÁNH TRÁI
    if left_speed >= 0:
        pwm_L_fwd.ChangeDutyCycle(left_speed)
        pwm_L_rev.ChangeDutyCycle(0)
    else:
        pwm_L_fwd.ChangeDutyCycle(0)
        pwm_L_rev.ChangeDutyCycle(abs(left_speed))
        
    # 4. ĐIỀU KHIỂN BÁNH PHẢI
    if right_speed >= 0:
        pwm_R_fwd.ChangeDutyCycle(right_speed)
        pwm_R_rev.ChangeDutyCycle(0)
    else:
        pwm_R_fwd.ChangeDutyCycle(0)
        pwm_R_rev.ChangeDutyCycle(abs(right_speed))

def stop():
    """Dừng khẩn cấp và ngắt Driver"""
    set_speed(0, 0)
    GPIO.output(config.EN_PIN, GPIO.LOW)