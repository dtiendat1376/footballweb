from source.api_client import FootballAPIClient
from config.constants import LEAGUE_IDS

def test():
    print("Testing API connection...")
    try:

        client = FootballAPIClient()

        epl_id = LEAGUE_IDS["EPL"]

        print(f"Testing API connection for league ID: {epl_id}...")
        data = client.get_standings(league_id=epl_id, season=2024)

        if data and "response" in data and len(data["response"]) > 0:
            print("API connection successful!")

            league_name = data["response"][0]["league"]["name"]
            country = data["response"][0]["league"]["country"]
            print(f"Data of: {league_name} ({country})")
            
        else:
            print("API connection established but no data returned. Please check the 'season' parameter.")
            print("Raw API response:", data)
            
    except Exception as e:
        print(f"An error occurred during the test: {e}")

if __name__ == "__main__":
    test()