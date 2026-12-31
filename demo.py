"""Score two made-up games offline. No API keys or network needed.

    python demo.py

The factor scores below are typed in by hand. In real use they would come
from injury, pace, market and weather data; that conversion is not built yet
(see README, Known gaps).
"""

from ALGO import GameData, SBMetaModelV7

EXAMPLES = [
    {
        "label": "Clean game, sharp money on the play",
        "game": GameData(
            injuries={}, depth={}, pace_snap={}, scheme={},
            market={"sharp_money": 78, "public_handle": 35},
            weather={}, volatility={}, matchup={}, props={},
        ),
        "records": {"rush_yds": 0.74},
        "inputs": {
            "props": {
                "rush_yds": {
                    "injuries": 75, "pace_snap": 70, "scheme": 72, "market": 70,
                    "weather": 65, "volatility": 60, "historic_correction": 60,
                    "live_recalibration": 50,
                },
            },
            "total": {
                "injuries": 60, "pace_snap": 68, "scheme": 62, "market": 55,
                "weather": 70, "volatility": 55, "historic_correction": 50,
                "live_recalibration": 50,
            },
        },
    },
    {
        "label": "Split backfield in bad weather",
        "game": GameData(
            injuries={}, depth={}, pace_snap={}, scheme={},
            market={"sharp_money": 25, "public_handle": 72},
            weather={"slop": True},
            volatility={"split_rushers": True, "weather_risk": True},
            matchup={"rz_play_split": 0.8}, props={},
        ),
        "records": {"rec_yds": 0.42},
        "inputs": {
            "props": {
                "rec_yds": {
                    "injuries": 80, "pace_snap": 75, "scheme": 78, "market": 70,
                    "weather": 40, "volatility": 45, "historic_correction": 50,
                    "live_recalibration": 50,
                },
            },
        },
    },
]


def main() -> None:
    model = SBMetaModelV7()
    for example in EXAMPLES:
        print(f"== {example['label']}")
        picks = model.run_game(example["game"], example["records"], example["inputs"])
        for pick in picks:
            print(f"  {pick.market:<6} {pick.selection:<8} {pick.confidence:5.1f}  {pick.tier}")
            for reason in pick.reasons:
                print(f"           + {reason}")
            for warning in pick.warnings:
                print(f"           ! {warning}")
        print()


if __name__ == "__main__":
    main()
