import streamlit as st
import pandas as pd
from datetime import datetime
from source.cache_manager import CacheManager
from source.predictor import FootballPredictor
from config.constants import SOCCERDATA_SEASON, API_SEASON_MAPPING, CURRENT_SEASON, LEAGUE_IDS

st.set_page_config(page_title="Football Predictor AI", layout="wide", page_icon="⚽")
st.title("⚽ Ứng Dụng Dự Đoán & Thống Kê Bóng Đá v3")
st.markdown("---")

cache_worker = CacheManager()
predictor = FootballPredictor()

st.sidebar.header("🛡️Configuration Hệ Thống")
selected_league_name = st.sidebar.selectbox(
    "Chọn giải đấu bạn muốn xem:",
    list(LEAGUE_IDS.keys())
)
league_id = LEAGUE_IDS[selected_league_name]

tab1, tab2, tab3 = st.tabs([
    "📊 Bảng Xếp Hạng (Standings)", 
    "📅 Lịch Thi Đấu & Dự Đoán (Fixtures)",
    "🔮 Đối Đầu Tự Do (Custom Match)"
])

chosen_season = API_SEASON_MAPPING.get(league_id, 2024)
standings_data = cache_worker.get_cached_standings(league_id, chosen_season)
fixtures_data = cache_worker.get_cached_fixtures(league_id, chosen_season)

if fixtures_data is None:
    fixtures_data = {}

all_fixtures = fixtures_data.get("response", [])
has_fixtures = len(all_fixtures) > 0


with tab1:
    st.subheader(f"Current Standings - {selected_league_name}")
    
    standings_data = cache_worker.get_cached_standings(league_id, CURRENT_SEASON)
    
    if standings_data and "response" in standings_data and len(standings_data["response"]) > 0:
        standings_list = standings_data["response"][0]["league"]["standings"][0]
        
        parsed_table = []
        for team in standings_list:
            parsed_table.append({
                "Rank": team["rank"],
                "Team": team["team"]["name"],
                "Matches": team["all"]["played"],
                "Wins": team["all"]["win"],
                "Draws": team["all"]["draw"],
                "Losses": team["all"]["lose"],
                "Goals For": team["all"]["goals"]["for"],
                "Goals Against": team["all"]["goals"]["against"],
                "Goal Difference": team["goalsDiff"],
                "Points": team["points"],
                "Form": team["form"]
            })
        
        df = pd.DataFrame(parsed_table)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("No standings data found")


with tab2:
    st.subheader(f"Upcoming Fixtures & Predictions - {selected_league_name}")
    
    if has_fixtures:
       
        upcoming_fixtures = [f for f in all_fixtures if f.get("fixture", {}).get("status", {}).get("short") in ["NS", "TBD"]]
        
        if len(upcoming_fixtures) == 0:
            st.info("ℹNo upcoming matches found in the current cache data. Here are the most recent matches for you to test the algorithm:")
            upcoming_fixtures = [f for f in all_fixtures if f.get("fixture", {}).get("status", {}).get("short") == "FT"][:5]

        for match in upcoming_fixtures:
            home_team = match["teams"]["home"]["name"]
            away_team = match["teams"]["away"]["name"]
            home_id = match["teams"]["home"]["id"]
            away_id = match["teams"]["away"]["id"]
            
            match_date_raw = match["fixture"]["date"]
            match_date = datetime.strptime(match_date_raw, "%Y-%m-%dT%H:%M:%S%z").strftime("%d/%m/%Y - %H:%M")
            referee = match["fixture"].get("referee", "Unknown")

            with st.expander(f" {home_team} vs {away_team}  |   {match_date}"):
                st.write(f"ℹ **Referee:** {referee}")
                
                if st.button(f"Prediction", key=f"btn_{match['fixture']['id']}"):
                    with st.spinner("Predictor is working..."):
                        prediction = predictor.predict_match(
                            home_team_id=home_id, 
                            away_team_id=away_id, 
                            referee_name=referee, 
                            fixtures_raw_data=fixtures_data
                        )
                        
                        st.markdown("#### Results:")
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric(label="⚽ Expected Score (Home - Away)", value=prediction["predicted_score"])
                        with col2:
                            st.metric(label="📈 Goals Trend", value=prediction["goals_prediction"])
                            st.caption(f"Total expected goals: {prediction['expected_goals']}")
                        with col3:
                            st.metric(label="🚩 Corner Kick Prediction", value=f"{prediction['predicted_corners']} kicks")
                        with col4:
                            st.metric(label="🟨 Card Prediction", value=f"{prediction['predicted_cards']} cards")
                            
                        st.info(f"🔄 **Throw-In Prediction:** About **{prediction['predicted_throw_ins']}** .")
    else:
        st.error("No fixtures data found for this league. Please check the API connection and cache status.")


with tab3:
    st.subheader("Custom Match Simulation")
    st.markdown("Create a custom match between any two teams in the league for AI to analyze their head-to-head form and predict the outcome.")

    if has_fixtures:
        
        teams_dict = {} 
        for match in all_fixtures:
            h_id = match["teams"]["home"]["id"]
            h_name = match["teams"]["home"]["name"]
            a_id = match["teams"]["away"]["id"]
            a_name = match["teams"]["away"]["name"]
            
            teams_dict[h_name] = h_id
            teams_dict[a_name] = a_id
        

        sorted_teams = sorted(list(teams_dict.keys()))
        

        box_col1, box_col2 = st.columns(2)
        
        with box_col1:
            custom_home_team = st.selectbox("Select Home Team:", sorted_teams, index=0)
        with box_col2:
            custom_away_team = st.selectbox("Select Away Team:", sorted_teams, index=min(1, len(sorted_teams) - 1))
            
        # Cho phép người dùng tùy chọn cấu hình trọng tài bắt chính cho trận tự chế này
        custom_referee = st.text_input("Referee Name (Optional - Leave blank if unknown):", "")
        
        st.markdown(" ")
        # Nút bấm kích hoạt mô hình dự đoán tự do
        if st.button("Run Custom Match Simulation", type="primary"):
            if custom_home_team == custom_away_team:
                st.error("Invalid match! Please select two different teams.")
            else:
                custom_home_id = teams_dict[custom_home_team]
                custom_away_id = teams_dict[custom_away_team]
                
                with st.spinner(f"Analyzing the match between {custom_home_team} and {custom_away_team}..."):
                    custom_prediction = predictor.predict_match(
                        home_team_id=custom_home_id,
                        away_team_id=custom_away_id,
                        referee_name=custom_referee,
                        fixtures_raw_data=fixtures_data
                    )
                    
                    st.markdown("### Results of the Custom Match Simulation")
                    
                    res_col1, res_col2, res_col3, res_col4 = st.columns(4)
                    with res_col1:
                        st.metric(label="Expected Score (Home - Away)", value=custom_prediction["predicted_score"])
                    with res_col2:
                        st.metric(label="Goals Trend", value=custom_prediction["goals_prediction"])
                        st.caption(f"Total expected goals: {custom_prediction['expected_goals']}")
                    with res_col3:
                        st.metric(label="Corner Kick Prediction", value=f"{custom_prediction['predicted_corners']} kicks")
                    with res_col4:
                        st.metric(label="Card Prediction", value=f"{custom_prediction['predicted_cards']} cards")

                        
                    st.info(f"🔄 **Throw-In Prediction:** About **{custom_prediction['predicted_throw_ins']}** .")