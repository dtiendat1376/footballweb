# source/predictor.py
import os
import json

class FootballPredictor:
    def __init__(self):
        self.fbref_data = {}
        # Hệ thống tự động nạp dữ liệu nền tảng nếu có file lưu bộ cào
        fbref_path = "data/fbref_league_39_2024.json"
        if os.path.exists(fbref_path):
            with open(fbref_path, "r", encoding="utf-8") as f:
                self.fbref_data = json.loads(f.read())

    def _extract_team_history(self, fixtures_history, team_name, team_id):
        """
        Hàm cốt lõi: Chỉ trích xuất thống kê từ các trận ĐÃ ĐÁ (FT) trong quá khứ 
        để tạo profile sức mạnh cho trận đấu SẮP TỚI (NS).
        """
        total_scored = 0
        total_conceded = 0
        total_corners = 0
        total_cards = 0
        match_count = 0
        corner_match_count = 0
        card_match_count = 0
        
        for match in fixtures_history:
            # 🔴 ĐIỀU KIỆN QUAN TRỌNG: Chỉ lấy các trận đã kết thúc (FT) để tính phong độ nền tảng
            if match["fixture"]["status"]["short"] == "FT":
                is_home = match["teams"]["home"]["id"] == team_id
                is_away = match["teams"]["away"]["id"] == team_id
                
                if is_home or is_away:
                    match_count += 1
                    # Tính toán hiệu suất bàn thắng
                    if is_home:
                        total_scored += match["goals"]["home"] or 0
                        total_conceded += match["goals"]["away"] or 0
                    else:
                        total_scored += match["goals"]["away"] or 0
                        total_conceded += match["goals"]["home"] or 0
                    
                    # Trích xuất phạt góc và thẻ phạt từ dữ liệu lịch sử
                    stats_list = match.get("statistics", [])
                    if len(stats_list) == 2:
                        team_stats = stats_list[0] if is_home else stats_list[1]
                        s_dict = {item["type"]: item["value"] for item in team_stats.get("statistics", [])}
                        
                        if "Corner Kicks" in s_dict and s_dict["Corner Kicks"] is not None:
                            total_corners += int(s_dict["Corner Kicks"])
                            corner_match_count += 1
                            
                        if "Yellow Cards" in s_dict or "Red Cards" in s_dict:
                            yellow = int(s_dict.get("Yellow Cards", 0) or 0)
                            red = int(s_dict.get("Red Cards", 0) or 0)
                            total_cards += yellow + (red * 2)
                            card_match_count += 1
                            
            if match_count >= 10: # Quét sâu 10 trận đã đá gần nhất để lấy phong độ chuẩn xác
                break
                
        # Tính toán chỉ số trung bình động (Moving Average)
        avg_scored = (total_scored / match_count) if match_count > 0 else 1.3
        avg_conceded = (total_conceded / match_count) if match_count > 0 else 1.3
        avg_corners = (total_corners / corner_match_count) if corner_match_count > 0 else 5.0
        avg_cards = (total_cards / card_match_count) if card_match_count > 0 else 2.2

        # So khớp tương đối tên giải đấu lớn nếu có file lưu đệm FBref
        search_name = team_name.lower() if team_name else ""
        for fbref_team_name, stats in self.fbref_data.items():
            fbref_name_lower = fbref_team_name.lower()
            if search_name in fbref_name_lower or fbref_name_lower in search_name:
                return {
                    "goals_scored": avg_scored,
                    "goals_conceded": avg_conceded,
                    "corners": float(stats.get("avg_corners", avg_corners)),
                    "cards": float(stats.get("avg_yellow", 2.1)) + (float(stats.get("avg_red", 0.06)) * 2),
                    "possession": 50
                }
            
        return {
            "goals_scored": avg_scored,
            "goals_conceded": avg_conceded,
            "corners": avg_corners,
            "cards": avg_cards,
            "possession": 50
        }
    
    def _get_referee_modifier(self, fixtures_history, referee_name):
        if not referee_name:
            return 1.0
        total_cards = 0
        match_count = 0
        for match in fixtures_history:
            if match["fixture"]["status"]["short"] == "FT" and match["fixture"].get("referee") == referee_name:
                match_count += 1
                stats_list = match.get("statistics", [])
                if len(stats_list) == 2:
                    cards_in_match = 0
                    for team_stats in stats_list:
                        s_dict = {item["type"]: item["value"] for item in team_stats.get("statistics", [])}
                        cards_in_match += int(s_dict.get("Yellow Cards", 0) or 0) + int(s_dict.get("Red Cards", 0) or 0) * 2
                    total_cards += cards_in_match
            if match_count >= 5:
                break
        if match_count == 0:
            return 1.0
        ref_avg = total_cards / match_count
        return ref_avg / 4.0

    def predict_match(self, home_team_id, away_team_id, referee_name, fixtures_raw_data):
        fixtures_history = fixtures_raw_data.get("response", [])
        
        # Nhận diện tên đội dựa trên ID (Hoạt động tốt cho cả trận sắp tới)
        home_team_name = f"Team_{home_team_id}"
        away_team_name = f"Team_{away_team_id}"
        for match in fixtures_history:
            if match["teams"]["home"]["id"] == home_team_id:
                home_team_name = match["teams"]["home"]["name"]
            if match["teams"]["away"]["id"] == away_team_id:
                away_team_name = match["teams"]["away"]["name"]

        # Trích xuất dữ liệu nền tảng
        home_profile = self._extract_team_history(fixtures_history, home_team_name, home_team_id)
        away_profile = self._extract_team_history(fixtures_history, away_team_name, away_team_id)
        ref_modifier = self._get_referee_modifier(fixtures_history, referee_name)

        # Mô hình Poisson dự đoán bàn thắng động cho trận đấu tương lai
        exp_home_goals = ((home_profile["goals_scored"] * 1.1) + (away_profile["goals_conceded"] * 0.9)) / 2
        exp_away_goals = ((away_profile["goals_scored"] * 0.9) + (home_profile["goals_conceded"] * 1.1)) / 2
        
        predicted_score = f"{round(exp_home_goals)} - {round(exp_away_goals)}"
        total_goals = exp_home_goals + exp_away_goals

        # Dự đoán Phạt góc trận đấu mới
        skill_gap = home_profile["goals_scored"] - away_profile["goals_scored"]
        base_corners_home = home_profile["corners"]
        base_corners_away = away_profile["corners"]
        
        if skill_gap > 0.4:
            base_corners_home *= 1.12
            base_corners_away *= 0.82
        elif skill_gap < -0.4:
            base_corners_home *= 0.82
            base_corners_away *= 1.12
            
        predicted_corners = base_corners_home + base_corners_away

        # Dự đoán Thẻ phạt trận đấu mới
        base_cards = home_profile["cards"] + away_profile["cards"]
        predicted_cards = base_cards * ref_modifier

        base_throw_ins = 42.0
        predicted_throw_ins = base_throw_ins * (0.95 if abs(skill_gap) > 0.4 else 1.05)

        return {
            "predicted_score": predicted_score,
            "goals_prediction": "Tài (Trên 2.5)" if total_goals > 2.5 else "Xỉu (Dưới 2.5)",
            "expected_goals": round(total_goals, 2),
            "predicted_corners": round(predicted_corners, 1),
            "predicted_cards": round(predicted_cards, 1),
            "predicted_throw_ins": round(predicted_throw_ins, 1)
        }