# SportsEdgePro

[![tests](https://github.com/ZekeRomero/SPORTSEDGEPRO/actions/workflows/tests.yml/badge.svg)](https://github.com/ZekeRomero/SPORTSEDGEPRO/actions/workflows/tests.yml)

A rule-based confidence score for NFL player props, sides and totals, plus
fetchers for SportsDataIO and OddsJam. It is a personal project for studying
how betting markets price games, not a trained model and not betting advice.

You give it a 0-100 score per factor (injuries, pace, scheme, market, weather,
volatility). It blends them with fixed weights, applies a few explicit rules,
and returns a confidence, a tier, and the reasons and warnings that moved the
number. The weights are hand-set and have not been backtested.

## Try it (no API keys)

```bash
pip install -r requirements.txt
python demo.py
```

```text
== Clean game, sharp money on the play
  prop   rush_yds  79.9  TIER_1
           + Historic hit streak (rush_yds): +4 pts.
           + Sharp/pro money split, +8 pts.
  total  OVER      68.1  TIER_2
           + Sharp/pro money split, +8 pts.

== Split backfield in bad weather
  prop   rec_yds   53.0  AVOID
           + Public over, sharp fade, -6 pts.
           + Red zone run/pass disparity in slop, +6 pts.
           ! Split workload risk in backfield, prop downgraded.
           ! Weather/field slop expected, drop WR/TE prop confidence.
           ! Historic negative hit-rate (rec_yds): -7 pts.
```

The factor scores in `demo.py` are typed in by hand.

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
| `demo.py` | Scores two made-up games offline |
| `sportsdataio.py` | Injuries, depth charts, weather and team stats from SportsDataIO |
| `oddsjam.py` | Odds, props and consensus data from OddsJam |
| `config.py` | Endpoints, request timeout and API headers; keys are read from the environment |
| `tests/` | Unit tests for the model and the fetchers (network mocked) |

## Live data setup

The fetchers need paid API keys, read from the environment. Creating a
fetcher without its key raises an error naming the missing variable.

```bash
export SPORTSDATAIO_API_KEY=...
export ODDSJAM_API_KEY=...
export SPORTSEDGE_REQUEST_TIMEOUT=10   # optional, seconds
```

## Use it from Python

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
pip install pytest ruff
pytest        # 19 tests, no network
ruff check .
```

## Known gaps

- The factor scores are supplied by the caller. Turning raw injury, pace and
  weather data into 0–100 scores is not built yet.
- `OddsJamFetcher.get_sharp_money_indicators` is a placeholder that returns
  zeros.
- The weights and adjustments are hand-set and have not been backtested, so
  there is no evidence yet that a higher tier wins more often.
- The market rule reads one sharp/public split per game and applies it to
  every pick in that game, whichever side the money is on.
- For totals and spreads the side (`OVER`/`UNDER`, `FAVE`/`DOG`) is derived
  from the same confidence number, so an `UNDER` at 40 means low confidence in
  the over, not 40% confidence in the under.

## License

MIT. See `LICENSE`.
