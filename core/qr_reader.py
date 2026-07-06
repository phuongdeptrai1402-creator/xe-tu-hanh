import cv2
from pyzbar.pyzbar import decode

def scan_qr(frame):
    """
    Quét mã QR trong khung hình camera.
    Trả về nội dung văn bản của mã QR (ví dụ: "TRAM_SAC"), hoặc None nếu không thấy.
    """
    # Chuyển ảnh sang đen trắng để pyzbar đọc nhanh hơn
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Hàm decode sẽ tìm tất cả QR trong ảnh
    barcodes = decode(gray)
    
    for barcode in barcodes:
        # Giải mã dữ liệu từ byte sang chuỗi string
        qr_data = barcode.data.decode("utf-8")
        
        # (Tùy chọn) Lấy tọa độ để vẽ khung vuông quanh mã QR lên màn hình
        (x, y, w, h) = barcode.rect
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, qr_data, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        return qr_data # Chỉ trả về mã QR đầu tiên tìm thấy
        
    return None