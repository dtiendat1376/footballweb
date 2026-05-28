# test_api.py
from source.api_client import FootballAPIClient
from config.constants import LEAGUE_IDS

def test():
    print("🚀 Bắt đầu test kết nối API...")
    try:
        # 1. Khởi tạo client (Nó sẽ tự đọc file .env)
        client = FootballAPIClient()
        
        # 2. Lấy ID giải Ngoại hạng Anh từ file constants
        epl_id = LEAGUE_IDS["EPL"]
        
        # 3. Gọi thử API lấy bảng xếp hạng mùa giải mới nhất
        print(f"📡 Đang kết nối tới API-Football để lấy dữ liệu giải ID: {epl_id}...")
        data = client.get_standings(league_id=epl_id, season=2024)
        
        # 4. Kiểm tra kết quả
        if data and "response" in data and len(data["response"]) > 0:
            print("✅ Kết nối API THÀNH CÔNG!")
            
            # In thử tên giải đấu để kiểm chứng
            league_name = data["response"][0]["league"]["name"]
            country = data["response"][0]["league"]["country"]
            print(f"📊 Dữ liệu nhận được từ giải: {league_name} ({country})")
            
        else:
            print("❌ Kết nối được nhưng API trả về dữ liệu rỗng. Hãy kiểm tra tham số 'season'.")
            print("Phản hồi thô từ API:", data)
            
    except Exception as e:
        print(f"❌ Đã xảy ra lỗi trong quá trình test: {e}")

if __name__ == "__main__":
    test()