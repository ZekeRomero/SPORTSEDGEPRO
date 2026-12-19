import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests

from config import REQUEST_TIMEOUT, SPORTSDATAIO_ENDPOINTS, get_sportsdataio_headers

logger = logging.getLogger(__name__)

class SportsDataIOFetcher:
    def __init__(self):
        self.headers = get_sportsdataio_headers()

    def _make_request(self, url: str) -> Optional[Dict[str, Any]]:
        try:
            response = requests.get(url, headers=self.headers, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data from SportsDataIO: {str(e)}")
            return None

    def get_current_season(self) -> int:
        """Get the current NFL season year."""
        return datetime.now().year if datetime.now().month > 6 else datetime.now().year - 1

    def get_current_week(self) -> Optional[int]:
        """Get the current NFL week number."""
        season = self.get_current_season()
        url = SPORTSDATAIO_ENDPOINTS['schedule'].format(season=season)
        schedule_data = self._make_request(url)
        if not schedule_data:
            return None

        current_date = datetime.now()
        for game in schedule_data:
            if not game.get('Date'):  # bye weeks have no date
                continue
            game_date = datetime.strptime(game['Date'], '%Y-%m-%dT%H:%M:%S')
            if game_date > current_date:
                return game['Week']
        return None

    def get_injuries(self, week: Optional[int] = None) -> Optional[Dict[str, List[Dict[str, Any]]]]:
        """Get injuries for all teams for the specified week."""
        if week is None:
            week = self.get_current_week()
            if week is None:
                return None

        url = SPORTSDATAIO_ENDPOINTS['injuries'].format(week=week)
        injuries_data = self._make_request(url)
        if not injuries_data:
            return None

        # Organize injuries by team
        injuries_by_team = {}
        for injury in injuries_data:
            team = injury['Team']
            if team not in injuries_by_team:
                injuries_by_team[team] = []
            injuries_by_team[team].append(injury)

        return injuries_by_team

    def get_depth_charts(self) -> Optional[Dict[str, Dict[str, List[Dict[str, Any]]]]]:
        """Get depth charts for all teams."""
        url = SPORTSDATAIO_ENDPOINTS['depth_charts']
        depth_data = self._make_request(url)
        if not depth_data:
            return None

        # Organize depth charts by team and position
        depth_by_team = {}
        for entry in depth_data:
            team = entry['Team']
            if team not in depth_by_team:
                depth_by_team[team] = {}

            position = entry['Position']
            if position not in depth_by_team[team]:
                depth_by_team[team][position] = []

            depth_by_team[team][position].append(entry)

        return depth_by_team

    def get_weather(
        self,
        season: Optional[int] = None,
        week: Optional[int] = None,
    ) -> Optional[Dict[str, Dict[str, Any]]]:
        """Get weather data for games in the specified week."""
        if season is None:
            season = self.get_current_season()
        if week is None:
            week = self.get_current_week()
            if week is None:
                return None

        url = SPORTSDATAIO_ENDPOINTS['weather'].format(season=season, week=week)
        weather_data = self._make_request(url)
        if not weather_data:
            return None

        # Organize weather data by game
        weather_by_game = {}
        for weather in weather_data:
            game_id = weather['GameID']
            weather_by_game[game_id] = weather

        return weather_by_game

    def get_team_stats(
        self,
        season: Optional[int] = None,
        week: Optional[int] = None,
    ) -> Optional[Dict[str, Dict[str, Any]]]:
        """Get team statistics for the specified week."""
        if season is None:
            season = self.get_current_season()
        if week is None:
            week = self.get_current_week()
            if week is None:
                return None

        url = SPORTSDATAIO_ENDPOINTS['team_stats'].format(season=season, week=week)
        stats_data = self._make_request(url)
        if not stats_data:
            return None

        # Organize team stats by team
        stats_by_team = {}
        for stats in stats_data:
            team = stats['Team']
            stats_by_team[team] = stats

        return stats_by_team
