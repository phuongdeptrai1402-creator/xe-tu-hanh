import RPi.GPIO as GPIO
import time
import config  # Gọi file cấu hình từ thư mục gốc

def setup():
    """Cấu hình chân cho HC-SR04"""
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(config.TRIG_PIN, GPIO.OUT)
    GPIO.setup(config.ECHO_PIN, GPIO.IN)
    GPIO.output(config.TRIG_PIN, False)
    # Không dùng time.sleep(0.5) ở đây để tránh làm chậm quá trình khởi động chung

def get_distance():
    """Phát xung và tính khoảng cách (cm)"""
    GPIO.output(config.TRIG_PIN, True)
    time.sleep(0.00001) 
    GPIO.output(config.TRIG_PIN, False)

    pulse_start_time = time.time()
    pulse_end_time = time.time()
    timeout = time.time() + 0.04 # Thêm timeout chống treo Pi nếu nhiễu sóng

    while GPIO.input(config.ECHO_PIN) == 0:
        pulse_start_time = time.time()
        if time.time() > timeout: return -1.0

    while GPIO.input(config.ECHO_PIN) == 1:
        pulse_end_time = time.time()
        if time.time() > timeout: return -1.0

    pulse_duration = pulse_end_time - pulse_start_time
    distance = (pulse_duration * 33000) / 2
    
    return round(distance, 2)