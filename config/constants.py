from datetime import datetime

LEAGUE_IDS = {
    "Ngoại hạng Anh (EPL)": 39,
    "La Liga": 140,
    "Serie A": 135,
    "V-League 1": 340,
    "V-League 2": 637,
    "Vietnam National Cup": 341,
    "Vietnam Super Cup": 831
}


SOCCERDATA_LEAGUE_MAPPING = {
    39: "ENG-Premier League",   
    140: "ESP-La Liga",          
    135: "ITA-Serie A"          
}

def get_realtime_season():
    now = datetime.now()
    current_year = now.year   
    current_month = now.month 

    if current_month <= 6:
        return current_year - 1
    else:
        return current_year

SOCCERDATA_SEASON = get_realtime_season()

API_SEASON_MAPPING = {
    39: 2024,   
    140: 2024,  
    135: 2024,  
    340: 2024,  
    637: 2024,  
    341: 2024,  
    831: 2024   
}

CURRENT_SEASON = 2024