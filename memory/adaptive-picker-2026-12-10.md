---
name: adaptive-picker-2026-12-10
description: Market context (regime scorecard) and S8_ADAPTIVE, the context-aware picker; what the recordings said about trend vs range, and the backtest
---

# Market context and S8 Adaptive Picker (10 Dec 2026, evening)

User (10 Dec): last week V2 made money, this week it lost; build a "very smart" new strategy that reads the live market (movement, OI, % change in OI, fluctuation, VIX, previous days), decides "today only CE / only PE / range-bound, be careful", picks among several strategies, keeps the context, and is backtested on the recorded days. Paper trading.

Scripts and outputs: `research/adaptive_2026-12-10/` (`explore.py`, `regime_check.py`, `v2_by_regime.py`, `gates.py`, `s8_backtest.py`, `trend_modes.py`, `results-*.txt`).

## What the data can and cannot support
- 6 full recorded days + 2 partial. No model can be trained on that. The context is a transparent scorecard; every reading is logged (`data/context/context-DATE.jsonl`, one line a minute) so thresholds can be checked and later fitted.
- All results below are in-sample. Variants of the same strategy ranged from +45k to +110k on the same 8 days by changing one setting: differences between variants are noise.

## Market context (`app/modules/strategies/context.py`)
- `MarketContext.observe(snapshot, vix)` every 30 s from the first snapshot → `Reading`: day open/high/low, session average, 30/60-min move, 30-min range and efficiency, place in the day's range, PCR and its 30-min change, **OI flow** = (ΔPE OI − ΔCE OI) within ±200 points over 30 min as a share of that OI, CE wall / PE floor, VIX and change, ATM straddle and 30-min change, previous day's high/low/close, gap.
- **Yardstick ("unit")**: average over the last 5 full days of the lower quartile of the 30-min range (10:00-15:00), kept in 30-70, default 40. Was 40-49.5 over 1-10 Dec; 38.4 for 11 Dec. Every distance threshold is a multiple of it, so thresholds follow the week.
- Six votes (+1 up / −1 down): 60-min move ≥ 1.2 units; NIFTY ≥ 0.5 unit from the session average; top/bottom quarter of a day range ≥ 3 units; OI flow ≥ 5%; PCR change ≥ 0.06 in 30 min; beyond the previous day's high/low.
- Regime: TREND_UP / TREND_DOWN = 3+ net votes with the price votes on that side; DEAD = 30-min range under 1 unit; RANGE otherwise; WARMUP in the first 30 minutes.
- Files: `data/context/days.json` (each day's levels + regime tallies + range quartiles) and `context-DATE.jsonl`. `catch_up()` rebuilds from the snapshot recordings at start-up (previous days, and today after a restart): 7 days in under a second. Replay tool primes it with the days before the replayed one.

## What the recordings said
1. **A trend reading did not predict the next hour.** After TREND_UP, NIFTY was higher 60 min later 32% of the time (mean −21 points); after TREND_DOWN it was lower 37% of the time (mean +18 against). Mean-reverting on 5 of 6 full days; 10 Dec afternoon was the one persistent drift.
2. V2's 52 trades by the regime at entry (`v2_by_regime.py`): RANGE 18 trades +20.6k · DEAD 15 trades +22.1k · TREND_UP 7 trades −0.3k · TREND_DOWN 9 trades −16.4k. Inside a trend regime: WITH the trend 7 trades −3.8k (29% wins), AGAINST it 9 trades −12.9k (the worst group). By the raw 30-min range: ≥ 60 points 17 trades +36.4k · 40-60 20 trades +5.0k · under 40 15 trades −15.2k.
   - The DEAD label did not separate V2's losers (+22.1k) while the fixed 40-point cut did (−15.2k). Cause: on 4 and 7 Dec the yardstick came from only 1-2 known days (49.5 and 47.5), so trades in a 40-49 point range were labelled dead; two of them were big winners. From 11 Dec it rests on 5 days (38.4). In the S8 backtest a fixed 40 gives +109.9k against +91.7k as built: the same effect, and within noise.
3. As engine rules on V2's setup (`gates.py`): context "range ≥ 40 + not against" reproduces V4 exactly (+99,716). Adding "don't chase" (skip when the score agrees with the trade ≥ 3) → +67.3k; ≥ 2 → +57.1k; ≥ 4 → +101.5k. No trade at all in a trend regime → +75.8k (worst day −2.4k). **"Only with the regime" (pure trend-following) → +1.3k, 35% wins, 3 up / 5 down days.** "Not against a fresh move" alone → +78.6k; "range" alone → +13.7k.
4. Selling a fade when the regime turns into a trend against it: −30k to −38k (sells trades that come back). Removed.

## S8_ADAPTIVE (`app/modules/strategies/s8_adaptive.py`), PAPER ONLY
Picker (`decide()`), every snapshot:
| Situation | Playbook |
|---|---|
| WARMUP | stand aside |
| Expiry day 09:45-12:30 | MOMENTUM: S7's breakout rules at half size (`S8_MOMENTUM_SIZE=0.5`) |
| Expiry day, other hours | stand aside |
| 30-min range under 1 unit (DEAD, or a creeping one-way market) | stand aside |
| 30-min range under 1.5 units | QUIET fade: V2's wall-fade setup, one limit sell for the whole position at +4.9% |
| 30-min range 1.5 units or more | FADE: V2's setup and V2's exits |
- Side: RANGE → CE or PE; TREND_UP → CE only; TREND_DOWN → PE only (`S8_TREND_MODE="with"`; "aside" and "both" exist). This is the user's "only CE / only PE" idea; the data was neutral on it (see below), so their choice is the default.
- A fade is skipped when NIFTY moved ≥ 0.5 unit against it in 30 min (V4's rule 2, scaled).
- Fades keep V2's hours (10:30-14:00, no 12:00-12:30) and a 15-min pause; momentum a 10-min pause. One position at a time. Signal types `S8_FADE_*`, `S8_QUIET_*`, `S8_MOMO_*` name the playbook; each trade's note records the regime; `S8_CONTEXT` log rows whenever the picker changes playbook; skipped setups logged with the reason (once per 5 min).
- Engine: `engine.context` fed in `process_snapshot`; `_enter_trade(..., lots=)`; S8 branches in `_evaluate_exits` / `_price_exit`; `StrategyDetail.context` (page panel "Market context"). Its own strategy (not an experiment copy): counts in the paper combined total like S7. Not in live `SUPPORTED_STRATEGIES`. Tests: `tests/test_context.py` (18), `tests/test_s8_adaptive.py` (31).

## Backtest as built on 10 Dec, 8 days, 10 lots, day stop on (`s8_backtest.py`); SUPERSEDED by the 11 Dec section at the end
| | Net | Trades | Win | Worst day | Days up / down |
|---|---|---|---|---|---|
| S1_FADE_V2 | +46,105 | 45 | 53% | −15,224 | 5 / 3 |
| S1_FADE_V4 | +71,793 | 29 | 55% | −13,820 | 5 / 3 |
| S7 (expiry days; at the ₹1,000 stop of 10 Dec. With its own ₹2,000 since 11 Dec: +86,451, 7 trades, 57%, no losing day) | +42,392 | 5 | 60% | −10,089 | 1 / 1 |
| **S8** | **+91,678** | 29 | 59% | **−2,352** | 6 / 2 |

S8 per day: 01 +22,718 · 02 −2,352 · 03 +16,797 · 04 +18,936 · 07 +8,459 · 08 +26,146 · 09 −1,580 · 10 +2,554. The day stop was never reached.
- By playbook: MOMENTUM 7 trades **+48,864** (two expiry mornings; rules chosen on those same two days; 1 Dec recording starts 10:41) · FADE 8 trades +37,307 · QUIET 14 trades +5,507 (6 target fills).
- By regime at entry: RANGE 18 trades +33.0k · TREND_UP 3 trades +6.0k · TREND_DOWN 1 trade +3.9k.
- **Without the momentum playbook: +50,204.** On the 6 normal days S8 made +42.8k against V2 +48.1k and V4 +81.4k: its fades are not better than V4's; its value is small losing days (worst −2.4k; 9 and 10 Dec −1.6k and +2.6k where V2 lost −10.6k and −15.2k).
- One-way market choices: only with the move +91.7k (default) · ignore the trend +97.9k · stand aside +70.0k. Trades inside a one-way regime: with the move 4 trades +9.8k, against 3 trades +4.7k.
- Sensitivity (one setting changed): no quiet playbook +90.2k; quiet target 3% +85.5k, 7% +92.3k, 10% +86.7k; quiet cut 1.25 units +102.0k, 2 units +86.6k; against rule off **+45.0k**; against 0.35 +90.4k, 0.75 +67.4k; dead 0.8 unit +83.9k, 1.2 +88.1k; trend score 2 +84.7k, 4 +95.8k; fixed yardstick 40 +109.9k; momentum at full size +140.9k.

## How to judge it
Playbook by playbook and regime by regime in the daily reports, for at least 3-4 weeks. First expiry day: Tue 15 Dec (S7 and S8's momentum playbook both trade on paper). The context log is the data set for a later fitted model.

## Update 11 Dec 2026: the confirmation rule, and two corrections to how the result should be read
**1. Confirmation rule (user approved: "yes add it").** On 10 Dec the label flipped RANGE ↔ TREND_DOWN more than ten times in 50 minutes because the score sat on the −2/−3 line, so setups were allowed or blocked by chance. Now `context.py` keeps the previous regime until a new reading has held `CTX_CONFIRM_SNAPSHOTS = 4` snapshots in a row (2 minutes). `Reading.raw_regime` is the snapshot's own reading, `Reading.regime` the confirmed one (strategies act on that). The first regime after the warm-up is taken at once. "Not moving" still stops trading at once (the picker checks the 30-minute range itself); waking up needs the 2 minutes. The page shows "Reading now: X · counts after it holds 2 minutes".
- Label changes per day, 09:45-15:00, all 8 days (`confirm_rule.py`): 255 → 98 (10 Dec: 50 → 14). Changes of "trade or not / which side": 231 → 118.
- S8 on the 8 days by the number of snapshots needed: 1 (no rule) +91,678 · 2 +95,099 · **4 (built) +86,205** · 6 +84,512 · 10 +77,157.

**2. Backtest as built now (confirmation 4, one-way market = only with the move), 10 lots, day stop on:**
| | Net | Trades | Win | Worst day | Days up / down |
|---|---|---|---|---|---|
| S1_FADE_V2 | +46,105 | 45 | 53% | −15,224 | 5 / 3 |
| S1_FADE_V4 | +71,793 | 29 | 55% | −13,820 | 5 / 3 |
| S7 (own stop ₹2,000) | +86,451 | 7 | 57% | none | 2 / 0 |
| **S8** | **+86,205** | 28 | 71% | **−19,120** | 7 / 1 |

S8 per day: 01 +22,718 · 02 +2,599 · 03 +16,049 · 04 +21,506 · 07 +11,958 · 08 +26,146 · 09 −19,120 (day stop reached by the last trade) · 10 +4,349.
- By playbook: MOMENTUM 7 trades +48,864 · FADE 8 trades +35,138 · QUIET 13 trades +2,203 (7 target fills). By regime at entry: RANGE 17 trades +18.5k · TREND_UP 3 trades +14.9k · TREND_DOWN 1 trade +3.9k.
- Six normal days: +37.3k (V2 +48.1k, V4 +81.4k). Without the momentum playbook the whole 8 days make +18.8k (the fades lose on the two expiry days).
- One-way market choices now: only with the move +86.2k (built) · ignore +92.0k · stand aside +57.6k. Inside a one-way regime: with the move 5 trades +25.2k, against 3 trades +4.7k.

**3. S8's "small losing days" were partly luck (correction to the 10 Dec text above).** With the rule, the 9 Dec fade that used to enter at 12:40:12 and exit one minute later on a wall collapse (−6,202) enters at 12:42:13, just AFTER that wall-collapse moment; the next exit signal came 32 minutes later (229.11 → 193.13): **−23,742 in one trade, 2.4 times the whole day stop.** Nothing in the context was wrong at 12:42 (range, score 0); the entry was simply two minutes later. Any fade (V2 has the same trade at −13,143) can lose about ₹2,400 per lot when the wall-collapse exit is slow, and a +4.9% target next to that is a poor ratio. The day stop does not cap a single trade. Variants that happen to miss that trade show a worst day of −2k to −9k; that is timing, not design. Told to the user; a per-trade loss cap is an open question (the 9 Dec exit study found tight stops made V2 worse, so it needs its own test).

**4. The expiry-morning result rests partly on a data gap (see profit-target-study, S7 section).** S8's 1 Dec is +22,718 as replayed and +4,095 if the last trade is priced before the gap at the end of that recording: S8's 8-day total is between **+67.6k and +86.2k**.

**5. Review findings fixed on 11 Dec** (from the check agents of the interrupted workflow; session-2026-12-11.md): `StrategyDetail.context` used `Any` without importing it, which would have failed the detail page of EVERY strategy after a deploy (fixed, and `tests/test_strategy_pages.py` now builds both page endpoints for every strategy). Tests: `tests/test_context.py` 21, `tests/test_s8_adaptive.py` 32.

## Update 11 Dec, later: the confirmation rule is switched OFF (user: "then revert it, why we need 2 minute if making more loses")
`CTX_CONFIRM_SNAPSHOTS = 1` (code kept, tests run it switched on). Why it was dropped: besides stopping the RANGE/TREND flip-flop it also delayed waking up from "not moving" by 2 minutes, which moved entries by 1-2 minutes and changed outcomes by chance (9 Dec 12:40 −6,202 became 12:42 −23,742). 8 days, 10 lots, day stop on: without +91,678, 29 trades, worst day −2,352 · with +86,205, 28 trades, worst day −19,120. S8 is back to the 10 Dec numbers (section "Backtest as built on 10 Dec"). Open idea, not built: confirmation only for the side choice, and a ₹1,500 per lot loss cap per trade.

