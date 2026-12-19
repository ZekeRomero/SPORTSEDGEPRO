"""Tests for the API fetchers. requests.get is replaced, so nothing hits the network."""
import os
import subprocess
import sys
from unittest import mock

import pytest
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import oddsjam  # noqa: E402
import sportsdataio  # noqa: E402


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status = status

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.exceptions.HTTPError(f"HTTP {self.status}")

    def json(self):
        return self.payload


@pytest.fixture
def keys(monkeypatch):
    monkeypatch.setenv("SPORTSDATAIO_API_KEY", "test-sdio")
    monkeypatch.setenv("ODDSJAM_API_KEY", "test-oj")


def test_missing_key_fails_with_a_clear_message(monkeypatch):
    monkeypatch.delenv("SPORTSDATAIO_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SPORTSDATAIO_API_KEY is not set"):
        sportsdataio.SportsDataIOFetcher()


def test_keys_come_from_the_environment(keys):
    assert sportsdataio.SportsDataIOFetcher().headers["Ocp-Apim-Subscription-Key"] == "test-sdio"
    assert oddsjam.OddsJamFetcher().headers["X-API-KEY"] == "test-oj"


def test_requests_have_a_timeout(keys):
    with mock.patch.object(requests, "get", return_value=FakeResponse([])) as get:
        sportsdataio.SportsDataIOFetcher().get_depth_charts()
        oddsjam.OddsJamFetcher().get_game_odds()
    for call in get.call_args_list:
        assert call.kwargs["timeout"] > 0


def test_http_error_returns_none(keys):
    with mock.patch.object(requests, "get", return_value=FakeResponse({}, status=500)):
        assert oddsjam.OddsJamFetcher().get_consensus_data() is None
        assert sportsdataio.SportsDataIOFetcher().get_depth_charts() is None


def test_injuries_are_grouped_by_team(keys):
    rows = [
        {"Team": "DEN", "Name": "A"},
        {"Team": "KC", "Name": "B"},
        {"Team": "DEN", "Name": "C"},
    ]
    with mock.patch.object(requests, "get", return_value=FakeResponse(rows)):
        by_team = sportsdataio.SportsDataIOFetcher().get_injuries(week=5)
    assert {team: [r["Name"] for r in v] for team, v in by_team.items()} == {
        "DEN": ["A", "C"],
        "KC": ["B"],
    }


def test_depth_charts_are_grouped_by_team_and_position(keys):
    rows = [
        {"Team": "DEN", "Position": "RB", "Name": "A"},
        {"Team": "DEN", "Position": "RB", "Name": "B"},
        {"Team": "DEN", "Position": "QB", "Name": "C"},
    ]
    with mock.patch.object(requests, "get", return_value=FakeResponse(rows)):
        depth = sportsdataio.SportsDataIOFetcher().get_depth_charts()
    assert [r["Name"] for r in depth["DEN"]["RB"]] == ["A", "B"]
    assert [r["Name"] for r in depth["DEN"]["QB"]] == ["C"]


def test_current_week_skips_bye_rows_without_a_date(keys):
    schedule = [
        {"Week": 1, "Date": None},  # bye week entry
        {"Week": 2, "Date": "2000-01-01T13:00:00"},  # already played
        {"Week": 3, "Date": "2999-01-01T13:00:00"},  # next game
    ]
    with mock.patch.object(requests, "get", return_value=FakeResponse(schedule)):
        assert sportsdataio.SportsDataIOFetcher().get_current_week() == 3


def test_sharp_money_placeholder_returns_zeros(keys):
    with mock.patch.object(requests, "get", return_value=FakeResponse({"any": "data"})):
        result = oddsjam.OddsJamFetcher().get_sharp_money_indicators("g1")
    assert result == {"sharp_money": 0.0, "public_handle": 0.0}


def test_demo_runs_without_keys(monkeypatch):
    env = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY")}
    out = subprocess.run(
        [sys.executable, "demo.py"], cwd=ROOT, env=env,
        capture_output=True, text=True, check=True,
    ).stdout
    assert "rush_yds" in out and "TIER_1" in out
