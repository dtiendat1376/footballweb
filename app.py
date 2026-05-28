# app.py
import streamlit as st
import pandas as pd
from datetime import datetime
from source.cache_manager import CacheManager
from source.predictor import FootballPredictor
from config.constants import SOCCERDATA_SEASON, API_SEASON_MAPPING, CURRENT_SEASON, LEAGUE_IDS

# 1. Cấu hình giao diện Web Streamlit
st.set_page_config(page_title="Football Predictor AI", layout="wide", page_icon="⚽")
st.title("⚽ Ứng Dụng Dự Đoán & Thống Kê Bóng Đá v3")
st.markdown("---")

# Khởi tạo các module lõi
cache_worker = CacheManager()
predictor = FootballPredictor()

# 2. Thanh bên (Sidebar) - Lựa chọn giải đấu
st.sidebar.header("🛡️Configuration Hệ Thống")
selected_league_name = st.sidebar.selectbox(
    "Chọn giải đấu bạn muốn xem:",
    list(LEAGUE_IDS.keys())
)
league_id = LEAGUE_IDS[selected_league_name]


# 3. Khởi tạo 3 Tab chức năng chính
tab1, tab2, tab3 = st.tabs([
    "📊 Bảng Xếp Hạng (Standings)", 
    "📅 Lịch Thi Đấu & Dự Đoán (Fixtures)",
    "🔮 Đối Đầu Tự Do (Custom Match)"
])

# --- XỬ LÝ DỮ LIỆU THÔ AN TOÀN TUYỆT ĐỐI KHÔNG SỢ NONE CORES ---
chosen_season = API_SEASON_MAPPING.get(league_id, 2024)
standings_data = cache_worker.get_cached_standings(league_id, chosen_season)
fixtures_data = cache_worker.get_cached_fixtures(league_id, chosen_season)

# Ép kiểu an toàn: Nếu cache lỗi trả về None, biến nó thành dict rỗng ngay lập tức
if fixtures_data is None:
    fixtures_data = {}

# Khai báo biến mảng an toàn bằng hàm .get() hợp pháp
all_fixtures = fixtures_data.get("response", [])
has_fixtures = len(all_fixtures) > 0


# ==========================================
# TAB 1: XỬ LÝ BẢNG XẾP HẠNG (STANDINGS)
# ==========================================
with tab1:
    st.subheader(f"📊 Bảng Xếp Hạng Hiện Tại - {selected_league_name}")
    
    standings_data = cache_worker.get_cached_standings(league_id, CURRENT_SEASON)
    
    if standings_data and "response" in standings_data and len(standings_data["response"]) > 0:
        standings_list = standings_data["response"][0]["league"]["standings"][0]
        
        parsed_table = []
        for team in standings_list:
            parsed_table.append({
                "Hạng": team["rank"],
                "Đội Bóng": team["team"]["name"],
                "Số Trận": team["all"]["played"],
                "Thắng": team["all"]["win"],
                "Hòa": team["all"]["draw"],
                "Thua": team["all"]["lose"],
                "Bàn Thắng": team["all"]["goals"]["for"],
                "Bàn Thua": team["all"]["goals"]["against"],
                "Hiệu Số": team["goalsDiff"],
                "Điểm Số": team["points"],
                "Phong Độ": team["form"]
            })
        
        df = pd.DataFrame(parsed_table)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("⚠️ Không tìm thấy dữ liệu bảng xếp hạng cho mùa giải này.")


# ==========================================
# TAB 2: LỊCH THI ĐẤU & DỰ ĐOÁN (FIXTURES)
# ==========================================
with tab2:
    st.subheader(f"📅 Lịch Thi Đấu & Dự Đoán Chỉ Số AI")
    
    if has_fixtures:
        # Lọc ra các trận đấu chưa diễn ra dựa trên mảng all_fixtures an toàn đã bóc tách ở trên
        upcoming_fixtures = [f for f in all_fixtures if f.get("fixture", {}).get("status", {}).get("short") in ["NS", "TBD"]]
        
        if len(upcoming_fixtures) == 0:
            st.info("ℹ️ Không có trận đấu nào chưa diễn ra trong gói dữ liệu cache hiện tại. Dưới đây là các trận đấu gần đây nhất để bạn test thử thuật toán:")
            upcoming_fixtures = [f for f in all_fixtures if f.get("fixture", {}).get("status", {}).get("short") == "FT"][:5]

        for match in upcoming_fixtures:
            home_team = match["teams"]["home"]["name"]
            away_team = match["teams"]["away"]["name"]
            home_id = match["teams"]["home"]["id"]
            away_id = match["teams"]["away"]["id"]
            
            match_date_raw = match["fixture"]["date"]
            match_date = datetime.strptime(match_date_raw, "%Y-%m-%dT%H:%M:%S%z").strftime("%d/%m/%Y - %H:%M")
            referee = match["fixture"].get("referee", "Chưa cập nhật trọng tài")

            with st.expander(f"⚔️ {home_team} vs {away_team}  |  🕒 {match_date}"):
                st.write(f"ℹ️ **Trọng tài bắt chính:** {referee}")
                
                if st.button(f"🔮 Chạy mô hình dự đoán trận này", key=f"btn_{match['fixture']['id']}"):
                    with st.spinner("🤖 Trí tuệ nhân tạo đang phân tích dữ liệu..."):
                        prediction = predictor.predict_match(
                            home_team_id=home_id, 
                            away_team_id=away_id, 
                            referee_name=referee, 
                            fixtures_raw_data=fixtures_data
                        )
                        
                        st.markdown("#### 📊 Kết quả dự đoán từ Hệ thống:")
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric(label="⚽ Tỷ Số Kỳ Vọng (Home - Away)", value=prediction["predicted_score"])
                        with col2:
                            st.metric(label="📈 Xu Hướng Bàn Thắng", value=prediction["goals_prediction"])
                            st.caption(f"Tổng bàn thắng mong đợi: {prediction['expected_goals']}")
                        with col3:
                            st.metric(label="🚩 Dự Đoán Phạt Góc", value=f"{prediction['predicted_corners']} quả")
                            st.caption("Đã tính hệ số lệch trình & ép sân")
                        with col4:
                            st.metric(label="🟨 Dự Đoán Thẻ Phạt", value=f"{prediction['predicted_cards']} thẻ")
                            st.caption("Đã nhân hệ số nghiêm khắc trọng tài")
                            
                        st.info(f"🔄 **Dự đoán số quả ném biên:** Khoảng **{prediction['predicted_throw_ins']}** quả.")
    else:
        st.error("❌ Không thể tải danh sách lịch thi đấu. Hãy kiểm tra kết nối mạng hoặc file cache.")


# ==========================================
# TAB 3: ĐỐI ĐẦU TỰ DO (CUSTOM MATCH)
# ==========================================
with tab3:
    st.subheader("🔮 Giả Lập Đối Đầu Tự Do")
    st.markdown("Kiến tạo một cặp đấu bất kỳ trong giải đấu để AI phân tích phong độ chéo và dự đoán kết quả chỉ số.")

    if has_fixtures:
        # Tạo từ điển để trích xuất danh sách các đội bóng độc nhất trong giải đấu
        teams_dict = {}  # { "Tên đội bóng": ID_Đội }
        for match in all_fixtures:
            h_id = match["teams"]["home"]["id"]
            h_name = match["teams"]["home"]["name"]
            a_id = match["teams"]["away"]["id"]
            a_name = match["teams"]["away"]["name"]
            
            teams_dict[h_name] = h_id
            teams_dict[a_name] = a_id
        
        # Sắp xếp tên đội bóng theo thứ tự Alphabet để hiển thị đẹp mắt
        sorted_teams = sorted(list(teams_dict.keys()))
        
        # Thiết kế giao diện chọn đội bóng song song
        box_col1, box_col2 = st.columns(2)
        
        with box_col1:
            custom_home_team = st.selectbox("🏟️ Chọn Đội Chủ Nhà (Home):", sorted_teams, index=0)
        with box_col2:
            custom_away_team = st.selectbox("✈️ Chọn Đội Khách (Away):", sorted_teams, index=min(1, len(sorted_teams) - 1))
            
        # Cho phép người dùng tùy chọn cấu hình trọng tài bắt chính cho trận tự chế này
        custom_referee = st.text_input("📋 Tên trọng tài bắt chính (Tùy chọn - Để trống nếu không rõ):", "")
        
        st.markdown(" ")
        # Nút bấm kích hoạt mô hình dự đoán tự do
        if st.button("🔮 Chạy mô hình dự đoán cặp đấu tự chọn này", type="primary"):
            if custom_home_team == custom_away_team:
                st.error("❌ Trận đấu không hợp lệ! Vui lòng chọn hai câu lạc bộ khác nhau.")
            else:
                custom_home_id = teams_dict[custom_home_team]
                custom_away_id = teams_dict[custom_away_team]
                
                with st.spinner(f"🤖 Đang giả lập trận chiến giữa {custom_home_team} và {custom_away_team}..."):
                    custom_prediction = predictor.predict_match(
                        home_team_id=custom_home_id,
                        away_team_id=custom_away_id,
                        referee_name=custom_referee,
                        fixtures_raw_data=fixtures_data
                    )
                    
                    st.markdown("### 📊 Kết Quả Giả Lập Trận Đấu")
                    
                    res_col1, res_col2, res_col3, res_col4 = st.columns(4)
                    with res_col1:
                        st.metric(label="⚽ Tỷ Số Kỳ Vọng (Home - Away)", value=custom_prediction["predicted_score"])
                    with res_col2:
                        st.metric(label="📈 Xu Hướng Bàn Thắng", value=custom_prediction["goals_prediction"])
                        st.caption(f"Tổng bàn thắng mong đợi: {custom_prediction['expected_goals']}")
                    with res_col3:
                        st.metric(label="🚩 Dự Đoán Phạt Góc", value=f"{custom_prediction['predicted_corners']} quả")
                        st.caption("Đã tính hệ số lệch trình & ép sân")
                    with res_col4:
                        st.metric(label="🟨 Dự Đoán Thẻ Phạt", value=f"{custom_prediction['predicted_cards']} thẻ")
                        st.caption("Đã nhân hệ số nghiêm khắc trọng tài")
                        
                    st.info(f"🔄 **Dự đoán số quả ném biên:** Khoảng **{custom_prediction['predicted_throw_ins']}** quả (Biến động theo kịch bản thế trận đôi bên).")
    else:
        st.warning("⚠️ Không thể khởi tạo menu chọn đội do thiếu dữ liệu lịch sử giải đấu.")