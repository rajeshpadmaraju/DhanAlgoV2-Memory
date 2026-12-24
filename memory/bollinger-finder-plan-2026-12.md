---
name: bollinger-finder-plan-2026-12
description: Approved plan (24 Dec 2026) for a reusable strategy finder, first used on Bollinger Bands; find on 2025, check on 2026
metadata:
  type: plan
  status: done
---

## Status

| Step | Status |
|---|---|
| 1. Plan saved and indexed | done |
| 2. Data, indicators, simulator and their checks | done |
| 3. Bollinger ideas, `find` on 2025, finalists committed | done |
| 4. `check` on 2026 Jan-Nov, `recorded` on December | done |
| 5. Report `bollinger-finder-2026-12.md` | done |
| 6. Result shown to the user; building on paper is a separate plan | done: nothing passed (0 PASS, 2 WATCH, 3 FAIL), nothing built |

Changed from the plan: quiet bands use "narrowest 20% / 10%" instead of width 2.0 / 2.5 (the width does not change how narrow the bands rank).

# Bollinger strategy finder

## Context

You want the best strategy built around Bollinger Bands, combined with other ideas, found by testing rather than guessing. No strategy so far uses the bands; the only existing piece is the "Bollinger re-entry" display rule on the NIFTY 50 tab.

Your choices:
- **What to build:** a reusable strategy-finder tool. You pick from its report what gets built later.
- **Data:** find on 2025, check on 2026.
- **If nothing passes:** report it, build nothing.
- **Trades:** test both buying CE/PE and selling the straddle.

Earlier searches shape the design. When 629 filter pairs were tried on S8, fewer survived the second year than luck alone would give. So this tool must measure luck, not just rank profits.

**Not in this plan:** any change to the backend, website, server, paper strategies or live trading.

## What gets built

A new folder in the notes repo, next to the other research: `DhanAlgoV2-Memory/research/strategy_finder/`

| File | Job |
|---|---|
| `finder.py` | The commands: `find`, `check`, `recorded`, `report` |
| `data.py` | Loads days, builds 3/5/15-minute candles, calculates indicators |
| `simulate.py` | Prices each trade: bought option, or sold straddle with a stop on each leg |
| `ideas/bollinger.py` | The Bollinger rules, partners and exits. A later idea is one more file here |
| `test_finder.py` | Tests |

Large cache files go in the backend's `data/server/history/`, which is not in git.

## What it tests

**Bollinger signals** (20 candles; width 2.0 and 2.5; 3, 5 and 15-minute candles)
1. **Re-entry:** closes outside a band, then back inside → trade towards the middle.
2. **Squeeze breakout:** bands among their narrowest 20% of recent days, then a close outside → follow it.
3. **Band walk:** two closes in a row outside the same band → follow it.
4. **Middle-band pullback:** bands sloping, price returns to the middle line and turns → follow the slope.
5. **Quiet bands (selling):** narrow bands → sell the ATM straddle, 25% stop on each leg.

**Partners:** EMA 20/50 trend, ADX low, ADX high, RSI extreme, three time windows, 15-minute OI flow, OI wall within 25 points, IV skew, expiry day, non-expiry day. Selling uses only the partners that have no direction.

**Exits for buying:** 30 min, 60 min, middle band, 20% trailing stop, 15:10. No tight stop/target pairs: the 17 Dec study showed they lose to costs.

Each signal is tried alone and with one partner (about 1,560 buying combinations). Two partners are tried only when each one helped by itself.

## Rules for a fair test

- **Real data only:** Dhan's NIFTY candles and 1-minute option history. December 2024 candles are used only to warm up the indicators.
- **No peeking:** a signal uses finished candles and the previous minute's OI; the trade fills at the next minute's open.
- **Your trading rules apply:** 10 lots, today's Dhan charges, 0.5% slippage per fill, ₹1,000 per lot day stop, one position at a time, no entry on expiry afternoon.
- **Luck check:** the whole 2025 search is repeated on shuffled days (signals from one day, prices from another). A real rule must beat the best result found in 95% of the shuffled searches.
- **2026 stays closed:** `find` saves at most 5 finalists. `check` runs only those, on January-November 2026, and logs every time 2026 is opened.

### Verdicts, fixed before any results

| Verdict | Needs |
|---|---|
| **PASS** | All of the conditions below |
| **WATCH** | Profit in both years, but misses at least one condition |
| **FAIL** | Loses in either year |

- **2025:** 40+ trades, t of 2 or more on daily results, 7+ months positive, profitable without its best 5 days, similar settings also profitable, beats the luck check.
- **2026:** profitable with t of 2.3 or more (strict because 5 finalists are tried), profitable without its best 5 days, still profitable at double slippage.
- **The bands must add something:** it must beat the partner without the bands, in both years. Otherwise "sell the expiry straddle" would pass on E1's own result.

December 2026 is kept apart: `recorded` replays the finalists on your recorded days (3-21 Dec) using real ticks and bid/ask prices. It checks the fills; those days are too few to decide a verdict.

**Known limit:** 2026 is new for Bollinger rules, but IV skew, the OI wall and the expiry straddle were already looked at on 2026. The report marks any finalist that uses them.

## Code to reuse (in the notes repo's `research/`)

- `r_strategies_2026-12-16/bench.py`: `Day`, `day()`, `charges()`, `slip()`, `pmap()`, expiry calendar
- `r_strategies_2026-12-16/wing_check.py`: `model()`, for options that leave the ATM±10 strikes
- `pdh_pdl_2026-12-22/history.py` and `a4_versions.py`: NIFTY candle loader, `ranks()` for walls
- `vol_scenarios_2026-12-21/extract.py`: IV skew and the straddle with leg stops
- `pdh_pdl_2026-12-22/run.py` and `vol_scenarios_2026-12-21/recorded_check.py`: recorded ticks and bid/ask fills
- Website `src/lib/nifty50/indicators.ts`: the Bollinger formula to match, so results agree with your chart

## Steps

1. Save this plan as `memory/bollinger-finder-plan-2026-12.md`, add it to `_INDEX.md` and commit, as your rule asks.
2. Build data, indicators and simulator; pass the checks below.
3. Add the Bollinger ideas and run `find` on 2025. Save and commit the finalists before opening 2026.
4. Run `check` once on 2026, then `recorded` on December.
5. Write the report to `memory/bollinger-finder-2026-12.md`: verdicts, month-by-month results, worst day, deepest fall, the luck comparison and what failed. Update the index and commit.
6. Show you the result. If something passes and you choose it, building it on paper is a separate plan.

Commits go only to the notes repo, only for my own files (three large `.pkl` files there are already uncommitted and stay untouched). Nothing is pushed.

## Verification

- **Bands match the chart:** same numbers as `indicators.ts` on the same candles.
- **No peeking:** changing prices after a signal must not change that signal.
- **Buying prices are right:** re-pricing A4's 2025 trades gives the same net results as the 22 Dec study.
- **Selling prices are right:** E1's rule, with that study's costs, matches `results_monthly_2025.txt`.
- **The finder works:** a planted rule that knows the future must PASS, and random signals must not.
- **Finalists checked by hand:** 5 trades from each, compared with the raw candle and option files.
- Run with the backend's `.venv`: `pytest test_finder.py`, then the four commands in order. Long runs go in the background.
