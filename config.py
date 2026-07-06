# config.py
# ==========================================
# FILE CẤU HÌNH THÔNG SỐ VÀ CHÂN GPIO TOÀN HỆ THỐNG
# ==========================================

# 1. CẢM BIẾN SIÊU ÂM (HC-SR04)
TRIG_PIN = 23
ECHO_PIN = 24

# 2. CẢM BIẾN CÂN NẶNG (HX711)
DAT_PIN = 5
CLK_PIN = 6
SCALE_FACTOR = 434.58
ZERO_OFFSET = 0.0

# 3. ĐO ĐIỆN ÁP PIN (MCP3204)
V_REF = 3.3
R1 = 10000.0         
R2 = 1000.0          
DIVIDER_RATIO = (R1 + R2) / R2  # = 11.0
CALIBRATION_FACTOR = 1.000 

# 4. MẠCH CẢNH BÁO (NE555)
ALERT_PIN = 26

# 5. MÀN HÌNH LCD 2004 (Giao tiếp I2C)
I2C_ADDR  = 0x27  # Đổi thành 0x3F nếu màn hình không lên
LCD_WIDTH = 20    # Số ký tự tối đa trên 1 dòng

# 6. ĐỘNG CƠ (BTS7960)
EN_PIN = 25    # Chân Kích hoạt chung (Enable)
L_FWD  = 12    # Bánh TRÁI tiến
L_REV  = 13    # Bánh TRÁI lùi
R_FWD  = 20    # Bánh PHẢI tiến
R_REV  = 21    # Bánh PHẢI lùi