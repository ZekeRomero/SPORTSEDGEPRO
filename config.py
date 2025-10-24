import os
from typing import Dict, Any

# API Configuration
SPORTSDATAIO_API_KEY = os.getenv('SPORTSDATAIO_API_KEY', '')
ODDSJAM_API_KEY = os.getenv('ODDSJAM_API_KEY', '')

# SportsDataIO API endpoints
SPORTSDATAIO_BASE_URL = 'https://api.sportsdata.io/v3/nfl'
SPORTSDATAIO_ENDPOINTS = {
    'scores': f'{SPORTSDATAIO_BASE_URL}/scores/json/Scores/{{season}}',
    'schedule': f'{SPORTSDATAIO_BASE_URL}/scores/json/Schedules/{{season}}',
    'injuries': f'{SPORTSDATAIO_BASE_URL}/stats/json/Injuries/{{week}}',
    'depth_charts': f'{SPORTSDATAIO_BASE_URL}/stats/json/DepthCharts',
    'weather': f'{SPORTSDATAIO_BASE_URL}/stats/json/StadiumWeatherByGame/{{season}}/{{week}}',
    'player_stats': f'{SPORTSDATAIO_BASE_URL}/stats/json/PlayerGameStats/{{season}}/{{week}}',
    'team_stats': f'{SPORTSDATAIO_BASE_URL}/stats/json/TeamGameStats/{{season}}/{{week}}'
}

# OddsJam API endpoints
ODDSJAM_BASE_URL = 'https://api.oddsjam.com/api/v2'
ODDSJAM_ENDPOINTS = {
    'odds': f'{ODDSJAM_BASE_URL}/odds',
    'consensus': f'{ODDSJAM_BASE_URL}/consensus',
    'props': f'{ODDSJAM_BASE_URL}/props',
    'market_data': f'{ODDSJAM_BASE_URL}/market-data'
}

# API headers
def get_sportsdataio_headers() -> Dict[str, str]:
    return {
        'Ocp-Apim-Subscription-Key': SPORTSDATAIO_API_KEY,
        'Content-Type': 'application/json'
    }

def get_oddsjam_headers() -> Dict[str, str]:
    return {
        'X-API-KEY': ODDSJAM_API_KEY,
        'Content-Type': 'application/json'
    }