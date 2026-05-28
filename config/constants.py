# config/constants.py
from datetime import datetime

# 1. Danh sách mã ID giải đấu theo chuẩn API-Sports / API-Football
LEAGUE_IDS = {
    "Ngoại hạng Anh (EPL)": 39,
    "La Liga": 140,
    "Serie A": 135,
    "V-League 1": 340,
    "V-League 2": 637,
    "Vietnam National Cup": 341,
    "Vietnam Super Cup": 831
}

# Bổ sung vào config/constants.py để mapping tự động

SOCCERDATA_LEAGUE_MAPPING = {
    39: "ENG-Premier League",   # Ngoại hạng Anh
    140: "ESP-La Liga",          # La Liga
    135: "ITA-Serie A"           # Serie A
}

# 2. Hàm tự động tính toán năm bắt đầu của mùa giải hiện tại dựa trên thời gian thực
def get_realtime_season():
    now = datetime.now()
    current_year = now.year   # Năm hiện tại (Ví dụ: 2026)
    current_month = now.month # Tháng hiện tại
    
    # Đối với các giải châu Âu (EPL, La Liga), mùa giải mới thường bắt đầu từ tháng 7, tháng 8.
    # Nếu thời gian thực đang nằm ở nửa đầu năm (Tháng 1 -> Tháng 6), 
    # nghĩa là giải đấu đang ở giai đoạn lượt về của mùa giải bắt đầu từ năm ngoái.
    if current_month <= 6:
        return current_year - 1
    else:
        return current_year

# 3. PHÂN CHIA BIẾN MÙA GIẢI ĐỂ PHỐI HỢP XEN KẼ 2 NGUỒN DATA

# Mùa giải thực tế của hệ thống (Sử dụng cho Soccerdata để cào dữ liệu mới nhất)
# Kết quả tự động nhảy: 2025 (nếu là tháng 5/2026) hoặc 2026 (nếu sang tháng 8/2026)
SOCCERDATA_SEASON = get_realtime_season()

# Mùa giải cấu hình riêng cho API-Football (Gói Free)
# Bạn ép cố định về 2024 để lấy được Bảng xếp hạng và Lịch thi đấu mẫu ổn định, tránh lỗi "Mảng rỗng"
API_SEASON_MAPPING = {
    39: 2024,   # EPL mùa 2024-2025 (API Free truy cập ổn định)
    140: 2024,  # La Liga mùa 2024-2025
    135: 2024,  # Serie A mùa 2024-2025
    340: 2024,  # V-League mùa 2024-2025 (Đang diễn ra thực tế)
    637: 2024,  # V-League 2 mùa 2024-2025 (Đang diễn ra thực tế)
    341: 2024,  # Vietnam National Cup mùa 2024-2025 (Đang diễn ra thực tế)
    831: 2024   # Vietnam Super Cup mùa 2024-2025 (Đang diễn ra thực tế)
}

# Giữ lại biến này để tránh lỗi import ở các file cũ, mặc định lấy năm 2024
CURRENT_SEASON = 2024