import os
from typing import Dict


def require_env(name: str) -> str:
    value = os.getenv(name, '').strip()
    if not value:
        raise RuntimeError(f'{name} is not set. Export it before using this fetcher.')
    return value


REQUEST_TIMEOUT = float(os.getenv('SPORTSEDGE_REQUEST_TIMEOUT', '10'))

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

ODDSJAM_BASE_URL = 'https://api.oddsjam.com/api/v2'
ODDSJAM_ENDPOINTS = {
    'odds': f'{ODDSJAM_BASE_URL}/odds',
    'consensus': f'{ODDSJAM_BASE_URL}/consensus',
    'props': f'{ODDSJAM_BASE_URL}/props',
    'market_data': f'{ODDSJAM_BASE_URL}/market-data'
}

def get_sportsdataio_headers() -> Dict[str, str]:
    return {
        'Ocp-Apim-Subscription-Key': require_env('SPORTSDATAIO_API_KEY'),
        'Content-Type': 'application/json'
    }

def get_oddsjam_headers() -> Dict[str, str]:
    return {
        'X-API-KEY': require_env('ODDSJAM_API_KEY'),
        'Content-Type': 'application/json'
    }
