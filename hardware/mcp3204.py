import spidev
import time
import config

# Khởi tạo đối tượng SPI nhưng chưa mở ngay
spi = spidev.SpiDev()

def setup():
    """Mở cổng SPI giao tiếp MCP3204"""
    try:
        spi.open(0, 0)
        spi.max_speed_hz = 1000000
    except Exception:
        print("CẢNH BÁO: Lỗi SPI MCP3204! (Chưa bật SPI trong raspi-config?)")

def read_adc(channel):
    if channel < 0 or channel > 3: return -1
    
    command1 = 0x06
    command2 = (channel << 6)
    adc_response = spi.xfer2([command1, command2, 0x00])
    
    adc_value = ((adc_response[1] & 0x0F) << 8) + adc_response[2]
    return adc_value

def get_battery_info(samples=30):
    """Trả về 2 giá trị: (Điện áp V, Phần trăm %)"""
    total_adc = 0
    valid_samples = 0
    
    for _ in range(samples):
        val = read_adc(0)
        if val != -1:
            total_adc += val
            valid_samples += 1
        time.sleep(0.002)
        
    if valid_samples == 0: return (0.0, 0)
        
    avg_adc = total_adc / valid_samples
    v_ch0 = (avg_adc * config.V_REF) / 4096.0
    v_bat = v_ch0 * config.DIVIDER_RATIO * config.CALIBRATION_FACTOR
    
    v_bat = round(v_bat, 2)
    
    # Tính phần trăm Pin 3S
    if v_bat >= 12.6: percent = 100
    elif v_bat <= 9.6: percent = 0
    else: percent = int(((v_bat - 9.6) / (12.6 - 9.6)) * 100)
    
    return (v_bat, percent)

def cleanup():
    """Đóng SPI khi kết thúc"""
    spi.close()