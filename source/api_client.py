# src/api_client.py
import os
import requests
from dotenv import load_dotenv

# Tải các biến môi trường từ file .env
load_dotenv()

class FootballAPIClient:
    def __init__(self):
        # Lấy API Key từ file .env
        self.api_key = os.getenv("API_FOOTBALL_APIKEY")
        self.base_url = "https://v3.football.api-sports.io"
        
        if not self.api_key:
            raise ValueError("❌ Không tìm thấy API Key trong file .env!")
            
        self.headers = {
            "x-apisports-key": self.api_key
        }

    def get_standings(self, league_id, season):
        """Lấy bảng xếp hạng của một giải đấu"""
        url = f"{self.base_url}/standings"
        querystring = {"league": str(league_id), "season": str(season)}
        
        response = requests.get(url, headers=self.headers, params=querystring)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Lỗi gọi API Standings: {response.status_code}")
            return None

    def get_fixtures(self, league_id, season):
        """Lấy lịch thi đấu, kết quả VÀ THỐNG KÊ CHI TIẾT của một giải đấu"""
        url = f"{self.base_url}/fixtures"
        
        # 🔥 CẢI TIẾN: Thêm cấu hình timezone để đồng bộ giờ Việt Nam (ICT)
        # và giữ nguyên tham số lọc cốt lõi
        querystring = {
            "league": str(league_id), 
            "season": str(season),
            "timezone": "Asia/Ho_Chi_Minh" 
        }
        
        response = requests.get(url, headers=self.headers, params=querystring)
        if response.status_code == 200:
            data = response.json()
            
            # Kiểm tra xem dữ liệu trả về có sạch không
            if data and "response" in data:
                return data
            return {"response": []}
        else:
            print(f"Lỗi gọi API Fixtures: {response.status_code}")
            return None