"""Tests for the confidence model in ALGO.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ALGO import GameData, SBMetaModelV7, tier_from_conf  # noqa: E402


def make_game(**overrides):
    base = dict(
        injuries={}, depth={}, pace_snap={}, scheme={}, market={},
        weather={}, volatility={}, matchup={}, props={},
    )
    base.update(overrides)
    return GameData(**base)


def test_tier_boundaries():
    assert tier_from_conf(70) == "TIER_1"
    assert tier_from_conf(69.9) == "TIER_2"
    assert tier_from_conf(65) == "TIER_2"
    assert tier_from_conf(60) == "TIER_3"
    assert tier_from_conf(59.9) == "AVOID"


def test_segment_blend_uses_weights_and_ignores_unknown_segments():
    model = SBMetaModelV7()
    conf = model.segment_blend({"injuries": 100, "market": 100, "made_up": 100})
    assert abs(conf - 35.0) < 1e-9  # 0.20 + 0.15


def test_weights_sum_to_one():
    assert abs(sum(SBMetaModelV7().segment_weights.values()) - 1.0) < 1e-9


def test_two_volatility_triggers_cap_confidence():
    model = SBMetaModelV7()
    game = make_game(volatility={"split_rushers": True, "weather_risk": True})
    reasons, warnings = [], []
    assert model.volatility_adjust(85, game, reasons, warnings) == 60
    assert len(warnings) == 2


def test_one_volatility_trigger_warns_but_does_not_cap():
    model = SBMetaModelV7()
    game = make_game(volatility={"split_rushers": True})
    warnings = []
    assert model.volatility_adjust(85, game, [], warnings) == 85
    assert len(warnings) == 1


def test_historic_correction_penalty_and_bonus():
    model = SBMetaModelV7()
    assert model.historic_correction(60, "rush_yds", {"rush_yds": 0.4}, [], []) == 53
    assert model.historic_correction(60, "rush_yds", {"rush_yds": 0.8}, [], []) == 64
    assert model.historic_correction(60, "rush_yds", {}, [], []) == 60


def test_sharp_money_boost_and_public_fade():
    model = SBMetaModelV7()
    sharp = make_game(market={"sharp_money": 75, "public_handle": 40})
    public = make_game(market={"sharp_money": 20, "public_handle": 70})
    assert model.market_reweight(60, sharp, []) == 68
    assert model.market_reweight(60, public, []) == 54


def test_confidence_is_bounded_0_to_100():
    model = SBMetaModelV7()
    game = make_game(market={"sharp_money": 90, "public_handle": 10})
    segs = {k: 100 for k in model.segment_weights}
    pick = model.predict_prop("rush_yds", segs, game, {"rush_yds": 0.9})
    assert pick.confidence == 100
    assert pick.tier == "TIER_1"


def test_run_game_returns_one_pick_per_market():
    model = SBMetaModelV7()
    segs = {k: 70 for k in model.segment_weights}
    picks = model.run_game(
        make_game(), {}, {"props": {"a": segs, "b": segs}, "spread": segs, "total": segs}
    )
    assert [p.market for p in picks] == ["prop", "prop", "spread", "total"]
    total = picks[-1]
    assert total.selection == "OVER"  # blended confidence 70 > base 50


def test_live_update_moves_confidence_with_run_rate():
    model = SBMetaModelV7()
    assert model.live_update(60, {"run_rate": 0.7}, [], []) == 66
    assert model.live_update(60, {"run_rate": 0.4}, [], []) == 55
    assert model.live_update(60, {"run_rate": 0.5}, [], []) == 60
