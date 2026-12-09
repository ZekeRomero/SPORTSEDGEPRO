# SportsEdgePro

A rule-based confidence model for NFL sides, totals and player props, with
fetchers for the two data sources that feed it.

The model does not predict scores. It takes a 0–100 score per factor (injuries,
pace, scheme, market, weather, volatility), blends them with fixed weights, then
applies a handful of explicit adjustments. Every pick comes back with the
reasons and warnings that moved its confidence, so you can see why a number is
what it is.

> A personal project for studying how betting markets price games. Not betting
> advice.

## How a pick is scored

1. **Blend.** Each factor score is multiplied by its weight and summed.

   | Factor | Weight |
   | --- | --- |
   | Injuries | 0.20 |
   | Scheme | 0.17 |
   | Market | 0.15 |
   | Pace / snap counts | 0.13 |
   | Weather | 0.12 |
   | Volatility | 0.11 |
   | Historic correction | 0.07 |
   | Live recalibration | 0.05 |

2. **Volatility cap.** Split backfields, bad weather and returning defensive
   backs each add a warning. Two or more cap confidence at 60.
3. **Historic correction.** A prop type that has hit under 50% recently loses
   7 points; one hitting over 70% gains 4.
4. **Market reweight.** Sharp money against a light public handle adds 8;
   heavy public money against the sharps subtracts 6.
5. **Red zone overlay.** A lopsided red zone play split on a sloppy field adds 6.
6. **Tier.** 70+ is Tier 1, 65–69 Tier 2, 60–64 Tier 3, anything lower is Avoid.

`live_update` adjusts a rush prop in-game from the observed run rate.

## Files

| File | What it does |
| --- | --- |
| `ALGO.py` | The model: `SBMetaModelV7`, `GameData`, `OutputPick` |
| `sportsdataio.py` | Injuries, depth charts, weather and team stats from SportsDataIO |
| `oddsjam.py` | Odds, props and consensus data from OddsJam |
| `config.py` | Endpoints and API headers; keys are read from the environment |
| `tests/` | Unit tests for the model |

## Setup

```bash
pip install -r requirements.txt
export SPORTSDATAIO_API_KEY=...
export ODDSJAM_API_KEY=...
```

## Usage

```python
from ALGO import GameData, SBMetaModelV7

model = SBMetaModelV7()
game = GameData(
    injuries={}, depth={}, pace_snap={}, scheme={},
    market={"sharp_money": 75, "public_handle": 40},
    weather={}, volatility={"split_rushers": True},
    matchup={}, props={},
)
scores = {"injuries": 80, "pace_snap": 70, "scheme": 75, "market": 70,
          "weather": 60, "volatility": 55, "historic_correction": 60,
          "live_recalibration": 50}

for pick in model.run_game(game, {"rush_yds": 0.72}, {"props": {"rush_yds": scores}}):
    print(pick.selection, pick.tier, round(pick.confidence, 1), pick.reasons, pick.warnings)
```

## Tests

```bash
pip install pytest
pytest
```

## Known gaps

- The factor scores are supplied by the caller. Turning raw injury, pace and
  weather data into 0–100 scores is not built yet.
- `OddsJamFetcher.get_sharp_money_indicators` is a placeholder that returns
  zeros.
- The weights and adjustments are hand-set and have not been backtested.
