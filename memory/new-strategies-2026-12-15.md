# Six new paper strategies, S9-S14 ("the lab"), built 15 Dec 2026

User, 14 Dec night: "create more strategies from our learnings ... or completely new ... entering after 11, previous 15m candle, points gap, change in OI / OI change % and how fast, first 2 hours then pick ... build it for paper trading", then "no need to take the existing strategies as base; build completely new strategies".

## What was built (backend, paper only, 10 lots, day stop ₹1,000/lot, not in the live broker's supported list)

| Id | Name | Buys when | Hours |
|---|---|---|---|
| S9_OI_SURGE | OI Surge | one strike within 150 pts grew ≥20% and ≥20,000 OI in 15 min: puts below spot → CE, calls above → PE | 10:30-14:00 |
| S10_CANDLE_BREAK | 15-Minute Candle Break | spot 10 pts beyond the last closed 15-min candle, and that candle closed beyond the one before | 11:00-14:00 |
| S11_TWO_HOUR_TREND | Two-Hour Trend | at 11:15 the day is judged once (move from open ≥ 1 unit, same side of the average); then pullbacks to the session average, with the trend | 11:15-14:00 |
| S12_SNAP_BACK | Snap Back | spot ≥ 2 units from the session average and not extending for 5 min → trade back toward the average | 10:30-14:00 |
| S13_WRITER_FLOW | Writer Flow | net (put − call) OI added within 200 pts ≥ 3% of that OI in 15 min, price not against | 10:30-14:00 |
| S14_SURGE_FLOW | Surge + Flow | S9's surge at 10% AND S13's flow pointing the same way | 10:30-14:00 |

Shared exit (strategies/lab.py): 12% premium stop, 8% trailing stop once 8% up, 30-minute cap, 15:00 hard exit; checked every 30s on the bid, the two stops also on live ticks (`LAB_TICK_STOPS`). 15-minute pause after an exit, one position per strategy. ATM option, never under ₹20.

Code: `config.py` (LAB_*, S9_*...S14_*, registry), `lab.py`, `s9_oi_surge.py` ... `s14_surge_flow.py`, engine hooks (`_detect_s9..14`, lab exit branch, `lab_state`), `context.day_series()`, replay DETECTORS, service `_rules`, `tests/test_lab_strategies.py` (56 tests; 15 deliberate rule-breaks all caught). Frontend: exit text for these strategies in `src/app/strategies/[id]/page.tsx` (badges S9...S14 are derived).

Safety check before handing over: all 339 trades of the 11 existing strategies (incl. live S8) on the 10 recorded days replay byte-identical with HEAD (36b6ef5) and with the new code, both with the new strategies running and without. 524 tests pass.

## Evidence (all in-sample: 1-14 Dec, 10 days, 2 of them partly recorded)

Method: research/new_strategies_2026-12-15. First a simple 30s simulation (buy at ask, sell at bid) of 7 entry ideas over ~970 setting combinations; ideas that flipped sign when settings moved were dropped. Then the built strategies through the real engine (ticks, primed context).

Engine replay, as built (net, 10 lots):

| | Net | Trades | Won | Worst day | Days up/down |
|---|---|---|---|---|---|
| S9 | +98,724 | 14 | 50% | −14,761 | 4/2 |
| S10 | +105,228 | 26 | 62% | −1,142 | 8/1 |
| S11 | +26,009 | 12 | 50% | −24,735 | 3/2 |
| S12 | +56,920 | 9 | 44% | −10,280 | 2/3 |
| S13 | +41,872 | 33 | 52% | −17,372 | 6/4 |
| S14 | +42,769 | 22 | 45% | −14,368 | 3/3 |

Each setting moved one step (engine): S9 +2k to +111k (weak at a 20-min window and at 30,000 minimum OI); S10 +22k to +87k for buffers 5-15; S11 −10k to +44k (one negative: turn over 3 min); S12 +20k to +57k; S13 −21k to +41k (window 10 min negative: the weakest); S14 +25k to +36k. Premium stop 8-20%: every strategy positive at every value. Trailing 6% instead of 8%: sum falls to +116k (S11, S13 slightly negative).

Dropped after testing: opening-range break (only the 60-minute version worked), previous day's high/low (5 trades, one big winner), 15-min candle fade (lost in every setting), bare candle break without buffer/agreement (coin toss; lost before 11:00), fade of the two-hour range on a no-trend day (lost in all 6), candle break + flow and snap back + flow combinations (worse than their parts).

## Read this before believing the table

- Rules and thresholds were chosen on the same 10 days they are scored on. Expect much less forward; some will lose.
- Few trades: S12 has 9, S11 12, S9 14. One 11 Dec trade is +57k of S9's +99k.
- They overlap: on 14 Dec 12:01 S9, S10 and S14 bought the same 25850 PE (S13 a minute later). Six strategies are not six independent bets.
- Judge them on paper days from 16 Dec on, strategy by strategy. Do not take any live on this evidence.

Status at writing (15 Dec ~01:45): code in the working trees, not committed, not deployed. The user commits backend + frontend; deploy outside market hours.
