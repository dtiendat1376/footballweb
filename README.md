# Football Predictor AI

Streamlit app for football standings, fixture browsing, and lightweight match prediction (score, goals trend, corners, cards, throw-ins).

## Features

- View league standings for supported leagues.
- Browse upcoming fixtures (or recent finished matches if no upcoming data is cached).
- Run AI-style match predictions per fixture.
- Simulate custom matchups between any two teams in a selected league.
- Daily local caching for standings and fixtures to reduce API calls.
- Optional historical team card/corner enrichment using FBref data.

## Project Structure

- `app.py`: Main Streamlit UI.
- `source/api_client.py`: API-Football client.
- `source/cache_manager.py`: Daily JSON cache read/write logic.
- `source/predictor.py`: Prediction logic.
- `source/data_scraper.py`: Download FBref historical stats.
- `config/constants.py`: League IDs and season mappings.
- `test_api.py`: Quick API connectivity test.
- `data/`: Cached standings, fixtures, and optional FBref files.

## Requirements

- Python 3.11+ (3.13/3.14 also works in this repo).
- API-Football API key.

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:

```env
API_FOOTBALL_APIKEY=your_api_key_here
```

## Run

Start the Streamlit app:

```bash
streamlit run app.py
```

Open the local URL shown by Streamlit (usually `http://localhost:8501`).

## Optional: Download FBref Historical Stats

This improves corner/card estimates in predictions.

```bash
python source/data_scraper.py
```

Generated files are saved under `data/` (for example `data/fbref_league_39_2024.json`).

## Quick API Test

```bash
python test_api.py
```

## Notes

- The app reads cached files by date and refreshes from API when cache is stale.
- `config/constants.py` currently pins API seasons to `2024` for supported leagues.
- Prediction outputs are heuristic and intended for analysis/experimentation, not guaranteed outcomes.

