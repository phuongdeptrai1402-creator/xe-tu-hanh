import RPi.GPIO as GPIO
import time
import config

# Biến cục bộ lưu giá trị trừ bì
_current_zero_offset = config.ZERO_OFFSET

def setup():
    """Khởi tạo chân giao tiếp HX711"""
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(config.CLK_PIN, GPIO.OUT)
    GPIO.setup(config.DAT_PIN, GPIO.IN)
    GPIO.output(config.CLK_PIN, GPIO.LOW)

def read_raw_data():
    """Đọc 24-bit dữ liệu thô"""
    timeout = time.time() + 0.5
    while GPIO.input(config.DAT_PIN) == 1:
        if time.time() > timeout: return None

    data = 0
    for _ in range(24):
        GPIO.output(config.CLK_PIN, GPIO.HIGH)
        GPIO.output(config.CLK_PIN, GPIO.LOW)
        data = (data << 1) | GPIO.input(config.DAT_PIN)

    GPIO.output(config.CLK_PIN, GPIO.HIGH)
    GPIO.output(config.CLK_PIN, GPIO.LOW)

    if data & 0x800000:
        data -= 0x1000000
    return data

def tare(samples=15):
    """Trừ bì (Lấy điểm 0)"""
    global _current_zero_offset
    total = 0
    valid_samples = 0
    
    for _ in range(samples):
        val = read_raw_data()
        if val is not None:
            total += val
            valid_samples += 1
        time.sleep(0.05)
        
    if valid_samples > 0:
        _current_zero_offset = total / valid_samples
        return True
    return False

def get_weight(samples=3):
    """Lấy cân nặng và quy đổi sang Gram"""
    total = 0
    valid_samples = 0
    
    for _ in range(samples):
        val = read_raw_data()
        if val is not None:
            total += val
            valid_samples += 1
        time.sleep(0.05)
        
    if valid_samples == 0: return None
        
    avg_raw = total / valid_samples
    weight_grams = (avg_raw - _current_zero_offset) / config.SCALE_FACTOR
    
    if weight_grams < 0: weight_grams = 0.0 # Lọc nhiễu âm
    return int(round(weight_grams))

def map_arduino(x, in_min, in_max, out_min, out_max):
    """Nén dữ liệu về dải 0-255 (1 byte)"""
    return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min