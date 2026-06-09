import os
import requests
from dotenv import load_dotenv

load_dotenv()

class FootballAPIClient:
    def __init__(self):
        
        self.api_key = os.getenv("API_FOOTBALL_APIKEY")
        self.base_url = "https://v3.football.api-sports.io"
        
        if not self.api_key:
            raise ValueError("No API key found!")
            
        self.headers = {
            "x-apisports-key": self.api_key
        }

    def get_standings(self, league_id, season):
        
        url = f"{self.base_url}/standings"
        querystring = {"league": str(league_id), "season": str(season)}
        
        response = requests.get(url, headers=self.headers, params=querystring)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error fetching standings: {response.status_code}")
            return None

    def get_fixtures(self, league_id, season):
        
        url = f"{self.base_url}/fixtures"
        
        querystring = {
            "league": str(league_id), 
            "season": str(season),
            "timezone": "Asia/Ho_Chi_Minh" 
        }
        
        response = requests.get(url, headers=self.headers, params=querystring)
        if response.status_code == 200:
            data = response.json()

            if data and "response" in data:
                return data
            return {"response": []}
        else:
            print(f"Error fetching fixtures: {response.status_code}")
            return None