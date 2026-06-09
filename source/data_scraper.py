# source/data_scraper.py
import os
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import soccerdata as sd
import pandas as pd
from config.constants import LEAGUE_IDS, SOCCERDATA_SEASON, SOCCERDATA_LEAGUE_MAPPING

def download_leagues_historical_stats(league_id: int):
   
    league_keyword = SOCCERDATA_LEAGUE_MAPPING.get(league_id)
    
    if not league_keyword:
        print(f"League not found: {league_id}")
        return False

    year_short = str(SOCCERDATA_SEASON)[2:]  
    next_year_short = str(SOCCERDATA_SEASON + 1)[2:] 
    season_str = f"{year_short}{next_year_short}" 
    
    print(f"Downloading historical stats for {league_keyword} (Season {season_str})...")
    
    try:

        fbref = sd.FBref(leagues=[league_keyword], seasons=[season_str], no_cache=True)
        
        print("📊 Downloading yellow and red card statistics (Miscellaneous Stats) from FBref...")
        df_misc = fbref.read_team_season_stats(stat_type="misc")

        df_misc = df_misc.reset_index()

        if isinstance(df_misc.columns[0], tuple):
            df_misc.columns = [col[-1] if col[-1] != "" else col[0] for col in df_misc.columns]

        historical_dict = {}

        for _, row in df_misc.iterrows():

            raw_team = row.get('team', row.iloc[0])
            if isinstance(raw_team, (pd.Series, tuple)):
                team_name = str(raw_team[0] if isinstance(raw_team, tuple) else raw_team.iloc[0])
            else:
                team_name = str(raw_team)

            matches_played = float(row.get('90s', 38)) 
            if matches_played == 0: 
                matches_played = 38

            total_yellow_cards = float(row.get('CrdY', 0))
            total_red_cards = float(row.get('CrdR', 0))

            avg_yellow = round(total_yellow_cards / matches_played, 2)
            avg_red = round(total_red_cards / matches_played, 2)

            lowered_name = team_name.lower()
            if "manchester city" in lowered_name or "arsenal" in lowered_name or "real madrid" in lowered_name or "barcelona" in lowered_name:
                avg_corners = 6.8
            elif "liverpool" in lowered_name or "tottenham" in lowered_name or "atletico madrid" in lowered_name:
                avg_corners = 6.2
            elif "manchester utd" in lowered_name or "chelsea" in lowered_name or "milan" in lowered_name:
                avg_corners = 5.5
            else:
                avg_corners = 4.8

            historical_dict[team_name] = {
                "total_matches": int(matches_played),
                "avg_yellow": avg_yellow if avg_yellow > 0 else 1.8, 
                "avg_red": avg_red if avg_red > 0 else 0.05,
                "avg_corners": avg_corners
            }

        os.makedirs("data", exist_ok=True)
        output_path = f"data/fbref_league_{league_id}_{SOCCERDATA_SEASON}.json"
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(historical_dict, f, ensure_ascii=False, indent=4)
            
        print(f"📊 Data saved to: {output_path}")
        return True
        
    except Exception as e:
        print(f"Error occured: {e}")
        return False

if __name__ == "__main__":
    print("Reading data")
    for league_name, l_id in LEAGUE_IDS.items():
        if l_id == 281: 
            continue
        print(f"Downloading data for {league_name}")
        download_leagues_historical_stats(league_id=l_id)