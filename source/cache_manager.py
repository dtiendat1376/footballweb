# src/cache_manager.py
import os
import json
from datetime import datetime
# ✅ ĐÃ SỬA: Import đúng thư mục src thay vì source để tránh ModuleNotFoundError
from source.api_client import FootballAPIClient 

class CacheManager:
    def __init__(self):
        self.client = FootballAPIClient()
        # Tự động tạo các thư mục lưu data nếu chưa có
        os.makedirs("data/standings", exist_ok=True)
        os.makedirs("data/fixtures", exist_ok=True)

    def _get_today_string(self):
        return datetime.now().strftime("%Y-%m-%d")

    def get_cached_standings(self, league_id, season):
        filepath = f"data/standings/league_{league_id}_{season}.json"
        today = self._get_today_string()

        # ✅ CẢI TIẾN: Thêm try-except phòng trường hợp file json bị hỏng, rỗng
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                if cached_data.get("updated_at") == today:
                    print(f"📦 Đọc dữ liệu Standings từ Cache Local (League: {league_id})")
                    return cached_data["data"]
            except (json.JSONDecodeError, KeyError):
                print(f"⚠️ File cache Standings lỗi hoặc rỗng. Sẽ tiến hành ghi đè dữ liệu mới.")
                pass # Nếu file lỗi, bỏ qua để đi xuống gọi API mới đè lên

        # Nếu chưa có cache hoặc cache cũ, gọi API mới
        print(f"🌐 Đang gọi API trực tiếp để lấy Standings (League: {league_id})...")
        raw_data = self.client.get_standings(league_id, season)
        
        if raw_data:
            cache_payload = {"updated_at": today, "data": raw_data}
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(cache_payload, f, ensure_ascii=False, indent=4)
            return raw_data
        return None

    def get_cached_fixtures(self, league_id, season):
        filepath = f"data/fixtures/league_{league_id}_{season}.json"
        today = self._get_today_string()

        # ✅ CẢI TIẾN: Thêm try-except phòng trường hợp file json bị hỏng, rỗng
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                if cached_data.get("updated_at") == today:
                    print(f"📦 Đọc dữ liệu Fixtures từ Cache Local (League: {league_id})")
                    return cached_data["data"]
            except (json.JSONDecodeError, KeyError):
                print(f"⚠️ File cache Fixtures lỗi hoặc rỗng. Sẽ tiến hành ghi đè dữ liệu mới.")
                pass # Nếu file lỗi, bỏ qua để đi xuống gọi API mới đè lên

        print(f"🌐 Đang gọi API trực tiếp để lấy Fixtures (League: {league_id})...")
        raw_data = self.client.get_fixtures(league_id, season)
        
        if raw_data:
            cache_payload = {"updated_at": today, "data": raw_data}
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(cache_payload, f, ensure_ascii=False, indent=4)
            return raw_data
        return None