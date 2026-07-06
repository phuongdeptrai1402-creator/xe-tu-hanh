import smbus
import time
import config

# Các hằng số tập lệnh của LCD
LCD_CHR = 1 
LCD_CMD = 0 

LCD_LINE_1 = 0x80 
LCD_LINE_2 = 0xC0 
LCD_LINE_3 = 0x94 
LCD_LINE_4 = 0xD4 

LCD_BACKLIGHT = 0x08  
ENABLE = 0b00000100    

bus = None

def setup():
    """Khởi tạo giao tiếp I2C với màn hình"""
    global bus
    try:
        bus = smbus.SMBus(1)
        for cmd in [0x33, 0x32, 0x06, 0x0C, 0x28, 0x01]:
            lcd_byte(cmd, LCD_CMD) 
        time.sleep(0.0005)
    except Exception:
        print("CẢNH BÁO: Lỗi I2C màn hình LCD! (Chưa bật I2C trong raspi-config?)")

def lcd_toggle_enable(bits):
    time.sleep(0.0001)
    bus.write_byte(config.I2C_ADDR, (bits | ENABLE))
    time.sleep(0.0001)
    bus.write_byte(config.I2C_ADDR, (bits & ~ENABLE))
    time.sleep(0.0001)

def lcd_byte(bits, mode):
    if bus is None: return
    bits_high = mode | (bits & 0xF0) | LCD_BACKLIGHT
    bits_low = mode | ((bits << 4) & 0xF0) | LCD_BACKLIGHT
    bus.write_byte(config.I2C_ADDR, bits_high)
    lcd_toggle_enable(bits_high)
    bus.write_byte(config.I2C_ADDR, bits_low)
    lcd_toggle_enable(bits_low)

def display_string(message, line):
    """In một chuỗi ký tự ra màn hình tại dòng chỉ định"""
    if bus is None: return
    # Tự động chèn thêm dấu cách cho đủ 20 ký tự để xóa chữ cũ bị dư
    message = str(message).ljust(config.LCD_WIDTH, " ")
    lcd_byte(line, LCD_CMD)
    for i in range(config.LCD_WIDTH):
        lcd_byte(ord(message[i]), LCD_CHR)

def clear():
    """Xóa trắng màn hình"""
    lcd_byte(0x01, LCD_CMD)