---
name: b-strategies-2026-12-24
description: B1-B9, the Bollinger Bands paper strategies and their own page (built 24 Dec 2026; not committed or deployed yet)
metadata:
  type: project
---

# B1-B9: Bollinger Bands strategies (paper only), 24 Dec 2026

The user asked for a new group "Bollinger Bands strategies" (B1, B2, ...) with its own tab, paper trading every day,
nothing existing changed. Asked right after the finder found no Bollinger edge (`bollinger-finder-2026-12.md`):
these are the published rules, built to be watched. **Never live unasked.**

**Status: built and tested on branch `bollinger-b-strategies` in both product repos. NOT committed, NOT deployed.**
The frontend dev site shows the tab already (it reads the working folder); it says "Failed to load" until the server has the backend.

## Rules (5-minute NIFTY candles, bands 20 / 2 SD as the NIFTY 50 page; judged once when a candle closes)

| | Entry | Exit |
|---|---|---|
| B1 Squeeze Breakout | band width lowest of 125 candles on one of the 6 before; first close outside | close across the middle band |
| B2 Band Walk | second close in a row outside, middle band moving that way over 3 candles | close across the middle band |
| B3 Band Re-entry | close outside, next close back inside | NIFTY at the middle band; stop = low/high of the two candles |
| B4 Double Bands | close into the 1-2 SD zone after a close between the 1 SD bands | close back inside the 1 SD band |
| B5 Band + RSI | band touch with RSI 14 <= 30 / >= 70, then within 3 candles a close past that candle's high / low | middle band; stop = low/high since the touch |
| B6 W-Bottom / M-Top | in 30 candles: low outside, bounce to the middle band, second low inside (gives back half the bounce), first close above the bounce | outer band; stop = second low |
| B7 Middle Pullback | middle band rising 5 candles, upper-band close in the last 12, no close under the middle since; dip to the middle, close above it and its open | outer band, or close across the middle, or the candle's low |
| B8 Breakout + OI Flow | first close outside + 15-min writers' flow >= 3% that way (as S13) | close across the middle band |
| B9 Fade at OI Wall | B3 + a top-3 put-OI strike below (call above) within 25 pts of the low (high) | as B3 |

All: ATM CE/PE, buys 09:30-14:45, sold 15:10, safety stop 30% of the premium (also on ticks), 15-minute pause, day stop
Rs 1,000 a lot, options under Rs 20 skipped, target trades need 10 points of room. A signal is taken only on the first
check within 90 s of the close, and only on a candle from the store (not one rebuilt from snapshots).

## Code

- Backend: `app/modules/strategies/b_bands.py` (rules + header), config `B_*` and 9 registry entries with `group="bollinger"`,
  engine `_detect_b1.._b9` + exit dispatch + tick stop, replay DETECTORS, service `get_group` + `_rules`,
  `GET /api/v1/strategies/group/bollinger[?date=]`. `StrategyInfo.group`: grouped strategies are not on the Strategies page
  and not in its totals (`combined_trades`, `get_overview`). Tests `tests/test_b_bands.py` (63); suite 1,296 passed.
  Three old tests changed by one line (they pin the Strategies page's list).
- Candles: earlier days from the NIFTY history (up to 4 full days, newest = last trading day), today from the engine's
  5-minute store candles, kept all day (the store gives only 40).
- Frontend: `/bollinger` page (bands now, NIFTY chart on 5m with bands and every buy / sale, cards, trades), nav item,
  `NiftyWorkspace` got optional `exits`, `initialTf`, `initialStudies`. Page checked in a scratch copy against a stub backend.

## Recorded days through the real engine (3-21 Dec, 13 days, 10 lots, after charges) — `research/b_strategies_2026-12-24/`

| | Trades | Won | Net |
|---|---|---|---|
| B1 | 3 | 0% | -37,697 |
| B2 | 10 | 20% | -78,146 |
| B3 | 24 | 42% | +53,814 |
| B4 | 25 | 16% | -1,66,925 |
| B5 | 9 | 67% | +52,531 |
| B6 | 2 | 0% | -38,341 |
| B7 | 3 | 33% | -12,010 |
| B8 | 8 | 12% | -80,682 |
| B9 | 13 | 54% | +78,135 |
| all | 97 | 32% | -2,29,323 |

13 days prove nothing either way. All 97 trades re-derived from the raw candle file and snapshots with separate code
(`check.py`): entry rule, timing, strike and exit rule agree (B6 / B7 entries and the option-chain part of B8 / B9 not re-derived).
At 10 lots one losing trade often reaches the day stop (Rs 10,000), so a reversal strategy can be done for the day after one loss.

Not done: the 2025-2026 history backtest of the built strategies (needs real 5-minute candles fed to the engine harness).
