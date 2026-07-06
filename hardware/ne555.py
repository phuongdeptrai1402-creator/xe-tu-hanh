import RPi.GPIO as GPIO
import config

def setup():
    """Cấu hình chân NE555"""
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(config.ALERT_PIN, GPIO.OUT)
    GPIO.output(config.ALERT_PIN, GPIO.LOW)

def set_alert(state):
    """Bật/Tắt còi và đèn cảnh báo (Truyền True hoặc False)"""
    if state:
        GPIO.output(config.ALERT_PIN, GPIO.HIGH)
    else:
        GPIO.output(config.ALERT_PIN, GPIO.LOW)