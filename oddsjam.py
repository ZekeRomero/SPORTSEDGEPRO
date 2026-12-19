import logging
from typing import Any, Dict, Optional

import requests

from config import ODDSJAM_ENDPOINTS, REQUEST_TIMEOUT, get_oddsjam_headers

logger = logging.getLogger(__name__)

class OddsJamFetcher:
    def __init__(self):
        self.headers = get_oddsjam_headers()

    def _make_request(self, url: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        try:
            response = requests.get(
                url, headers=self.headers, params=params, timeout=REQUEST_TIMEOUT
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data from OddsJam: {str(e)}")
            return None

    def get_game_odds(self, sport: str = 'football', league: str = 'nfl') -> Optional[Dict[str, Any]]:
        """Get current game odds for NFL games."""
        params = {
            'sport': sport,
            'league': league,
            'market_type': ['spread', 'moneyline', 'total']
        }

        url = ODDSJAM_ENDPOINTS['odds']
        return self._make_request(url, params)

    def get_player_props(self, sport: str = 'football', league: str = 'nfl') -> Optional[Dict[str, Any]]:
        """Get player props for NFL games."""
        params = {
            'sport': sport,
            'league': league,
            'market_type': ['player_props']
        }

        url = ODDSJAM_ENDPOINTS['props']
        return self._make_request(url, params)

    def get_consensus_data(self, sport: str = 'football', league: str = 'nfl') -> Optional[Dict[str, Any]]:
        """Get consensus betting data."""
        params = {
            'sport': sport,
            'league': league
        }

        url = ODDSJAM_ENDPOINTS['consensus']
        return self._make_request(url, params)

    def get_market_data(self, game_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed market data for a specific game."""
        params = {
            'game_id': game_id
        }

        url = ODDSJAM_ENDPOINTS['market_data']
        return self._make_request(url, params)

    def get_sharp_money_indicators(self, game_id: str) -> Dict[str, float]:
        """Analyze market data to identify sharp money movements."""
        market_data = self.get_market_data(game_id)
        if not market_data:
            return {'sharp_money': 0.0, 'public_handle': 0.0}

        # Placeholder: sharp-money detection from line movement and volume is
        # not implemented, so this always returns zeros. See README, Known gaps.
        return {
            'sharp_money': 0.0,  # Percentage of sharp money on one side
            'public_handle': 0.0  # Percentage of public money
        }
