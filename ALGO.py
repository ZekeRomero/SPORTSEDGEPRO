"""Rule-based confidence model for NFL props, sides and totals.

Factor scores (0-100) are supplied by the caller, blended with fixed weights,
then adjusted by the explicit rules below. Adjustments are in confidence
points, not percent.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Tuple


class Tier(Enum):
    TIER_1 = '70+'
    TIER_2 = '65-69'
    TIER_3 = '60-64'
    AVOID = '<60'

@dataclass
class GameData:
    injuries: Dict[str, Any]
    depth: Dict[str, Any]
    pace_snap: Dict[str, Any]
    scheme: Dict[str, Any]
    market: Dict[str, Any]
    weather: Dict[str, Any]
    volatility: Dict[str, Any]
    matchup: Dict[str, Any]
    props: Dict[str, Any]

@dataclass
class OutputPick:
    market: str
    selection: str
    confidence: float
    tier: str
    reasons: List[str]
    warnings: List[str]

def tier_from_conf(conf: float) -> str:
    if conf >= 70:
        return "TIER_1"
    if conf >= 65:
        return "TIER_2"
    if conf >= 60:
        return "TIER_3"
    return "AVOID"

class SBMetaModelV7:
    def __init__(self):
        self.segment_weights = {
            'injuries': 0.20,
            'pace_snap': 0.13,
            'scheme': 0.17,
            'market': 0.15,
            'weather': 0.12,
            'volatility': 0.11,
            'historic_correction': 0.07,
            'live_recalibration': 0.05,
        }
        self.base_conf = 50.0

    def segment_blend(self, segments: Dict[str, float]) -> float:
        # Blend segments (0-100 scale expected), weights override
        conf = 0.0
        for seg, val in segments.items():
            weight = self.segment_weights.get(seg, 0)
            conf += val * weight
        return conf

    def volatility_adjust(self, conf: float, gd: GameData, reasons: List[str], warnings: List[str]) -> float:
        # Two or more volatility triggers cap confidence at base + 10 (60)
        triggers = 0
        if gd.volatility.get('split_rushers'):
            triggers += 1
            warnings.append("Split workload risk in backfield, prop downgraded.")
        if gd.volatility.get('weather_risk'):
            triggers += 1
            warnings.append("Weather/field slop expected, drop WR/TE prop confidence.")
        if gd.volatility.get('secondary_health'):
            triggers += 1
            warnings.append("Returning DBs, downgrade explosive pass props.")
        if triggers >= 2:
            conf = min(conf, self.base_conf + 10)
        return conf

    def historic_correction(
        self,
        conf: float,
        prop_type: str,
        record: Dict[str, float],
        reasons: List[str],
        warnings: List[str],
    ) -> float:
        # record[prop_type] is the caller's recent hit rate for this prop type
        if prop_type in record:
            hit_rate = record[prop_type]
            if hit_rate < 0.50:
                conf -= 7
                warnings.append(f"Historic negative hit-rate ({prop_type}): -7 pts.")
            if hit_rate > 0.70:
                conf += 4
                reasons.append(f"Historic hit streak ({prop_type}): +4 pts.")
        return conf

    def market_reweight(self, conf: float, gd: GameData, reasons: List[str]):
        # If sharp/pro splits exist
        sharp = gd.market.get('sharp_money', 0)
        handle = gd.market.get('public_handle', 0)
        if sharp > 70 and handle < 50:
            conf += 8
            reasons.append("Sharp/pro money split, +8 pts.")
        elif sharp < 30 and handle > 60:
            conf -= 6
            reasons.append("Public over, sharp fade, -6 pts.")
        return conf

    def redzone_overlay(self, conf: float, gd: GameData, reasons: List[str]):
        if gd.matchup.get('rz_play_split', 0) > 0.7 and gd.weather.get('slop') is True:
            conf += 6
            reasons.append("Red zone run/pass disparity in slop, +6 pts.")
        return conf

    def dynamic_blend(
        self,
        segments: Dict[str, float],
        prop_type: str,
        gd: GameData,
        record: Dict[str, float],
    ) -> Tuple[float, List[str], List[str]]:
        conf = self.segment_blend(segments)
        reasons, warnings = [], []
        conf = self.volatility_adjust(conf, gd, reasons, warnings)
        conf = self.historic_correction(conf, prop_type, record, reasons, warnings)
        conf = self.market_reweight(conf, gd, reasons)
        conf = self.redzone_overlay(conf, gd, reasons)
        conf = max(0, min(100, conf))  # Bounds
        return conf, reasons, warnings

    def predict_prop(
        self,
        prop_name: str,
        segments: Dict[str, float],
        gd: GameData,
        record: Dict[str, float],
    ) -> OutputPick:
        conf, reasons, warnings = self.dynamic_blend(segments, prop_name, gd, record)
        tfinal = tier_from_conf(conf)
        return OutputPick(
            market="prop",
            selection=prop_name,
            confidence=conf,
            tier=tfinal,
            reasons=reasons,
            warnings=warnings
        )

    def predict_side_total(
        self,
        market: str,
        segments: Dict[str, float],
        gd: GameData,
        record: Dict[str, float],
    ) -> OutputPick:
        conf, reasons, warnings = self.dynamic_blend(segments, market, gd, record)
        tfinal = tier_from_conf(conf)
        pick = "OVER" if market == "total" and conf > self.base_conf else \
               "UNDER" if market == "total" else \
               "DOG" if market == "spread" and conf < self.base_conf + 5 else \
               "FAVE"
        return OutputPick(
            market=market,
            selection=pick,
            confidence=conf,
            tier=tfinal,
            reasons=reasons,
            warnings=warnings
        )

    def live_update(
        self,
        prev_conf: float,
        drive_data: Dict[str, Any],
        prev_reasons: List[str],
        prev_warnings: List[str],
    ) -> float:
        # In-game correction: e.g. if first three drives are all rushes, bump rush prop, downgrade pass prop
        run_rate = drive_data.get('run_rate', 0)
        if run_rate > 0.65:
            prev_conf += 6
            prev_reasons.append("Live drives heavy run, increased rush edge.")
            prev_conf = min(prev_conf, 90)
        elif run_rate < 0.45:
            prev_conf -= 5
            prev_warnings.append("Live pass script detected, reduced rush prop edge.")
            prev_conf = max(prev_conf, 0)
        return prev_conf

    def run_game(
        self,
        gdata: GameData,
        records: Dict[str, float],
        seg_inputs: Dict[str,
        Dict[str, float]],
    ) -> List[OutputPick]:
        """Main interface—takes game data and all breakdowns per prop/side/total."""
        picks = []
        for prop, segvals in seg_inputs.get("props", {}).items():
            picks.append(self.predict_prop(prop, segvals, gdata, records))
        if "spread" in seg_inputs:
            picks.append(self.predict_side_total("spread", seg_inputs["spread"], gdata, records))
        if "total" in seg_inputs:
            picks.append(self.predict_side_total("total", seg_inputs["total"], gdata, records))
        return picks

