---
name: profit-target-study-2026-12-10
description: S1_FADE_V5 (V2 + one 4.9% limit target) and the study behind it; targets, half-exits, break-even and trailing stops all tested on 1-10 Dec
---

# Profit target study and S1_FADE_V5 (10 Dec 2026, evening)

User (10 Dec): "Trades reached +3% to +8% but the targets sit at +40% and +80% ... with this 4.9% create a new version ... paper trade ... if it executes as a limit order, what happens? All the existing dates, check it."

Scripts and raw outputs: `research/profit_target_2026-12-10/` (`lib.py` = tick-level engine replay harness; `a_baseline`, `b_sweep`, `c_trades`, `d_live`, `e_daystop`, `f_s7_daystop` (11 Dec: S7's day stop from ₹500 to ₹3,000 per lot), `g_dec1_gap` (11 Dec: the gap at the end of the 1 Dec recording); `results-*.txt`). Run from the backend folder with its venv.

## Method
- Full engine replay of all 8 recorded days, 10 lots. Ticks fed between the 30 s snapshots on 3, 4, 7, 8, 9, 10 Dec (as the live engine sees them); 1 and 2 Dec have only 30 s snapshots (and are partial days).
- V2 baseline in this tick replay: **+26,278 on 52 trades** (the 30 s-only replay gave +25,648; 8 Dec differs because a T2 fills on a tick).
- The limit: buy price × 1.049 rounded UP to the 0.05 tick, resting from entry, whole position. It counts as filled only when a trade prints one tick ABOVE it. Touch vs one tick through: same result; two ticks through: −5.5k.

## Result: 4.9% on the whole position (S1_FADE_V5)
| | V2 | V5 (4.9%) |
|---|---|---|
| Trades | 52 | 57 |
| Net, 8 days | +26,278 | **+14,899** (−11,378) |
| Win rate | 48% | 61% |
| Avg win / avg loss | +5,780 / −4,378 | +3,453 / −4,817 |
| Worst day | −30,918 | −14,159 |
| Days up / down | 5 / 3 | 6 / 2 |

Per day V2 → V5: 01 +94 → +173 · 02 +18,970 → +13,494 · 03 +23,546 → +6,458 · 04 +19,039 → +14,702 · 07 +12,320 → +4,668 · 08 −2,050 → +1,778 · 09 −14,723 → −14,159 · 10 −30,918 → −12,215.
With the day stop on (see below): V2 +46,105 (45 trades), V5 +17,584 (51 trades).

**It helps on choppy days (8, 9, 10 Dec: +23.1k together) and costs on days with large moves (2, 3, 4, 7 Dec: −34.6k).**

## Why (V2's own 52 trades, same entries, `c_trades.py`)
- Best point of a trade before V2 sold: median +4.9%; a quarter under +1.8%; a quarter above +8.3%; top 10% above +15.2%.
- 26 of 52 reached +4.9% (median 2.7 min after the buy; 20 within 5 min). Of those: 6 ended as a LOSS in V2 (target gains +44.5k), 7 V2 sold lower but in profit (+8.4k), 13 V2 sold HIGHER (target loses −63.9k). Pure exit effect −11.0k.
- The other 26 never reached it: 21 losers, 5 small winners, −88.4k together. **A profit target cannot touch these; they are where the money is lost.** Most peaked under +3%.
- V2's profit comes from a handful of big winners (+11k to +17k each); any small target cuts them to about +5k.

## Other targets and shapes (`b_sweep.py`; every row a full replay; V2 = +26,278)
- Whole position at X%: 1.5% −51.9k · 2% −25.4k · 3% +5.7k · 4% +9.9k · **4.9% +14.9k** · 6% +5.5k · 7% +8.2k · 8% +13.2k · 10% +1.7k · 12% +14.5k · 15% +26.0k · 20% +27.2k · 30% +19.3k. None beats V2 by more than noise; leave-one-day-out pick of X: +2.5k vs V2 +26.3k.
- Half at X%, the other half on V2 exits / stop at the buy price / trailing 5% or 8%: all 16 variants below V2 (best: half at 10% + stop at buy price +22.7k).
- No target, protect after +X% (stop at buy price / buy +1% / +2%, or trail 3/5/8%): all 18 variants below V2 (best +23.2k).
- V4's entries + the target: V4 alone +99.7k; + 4.9% +55.1k (72% wins, worst day −2.5k); + 7% +66.3k (worst day −0.1k); + 15% +86.6k. Smoother, smaller.

## On the real live fills (`d_live.py`; 30 live trades, 7-10 Dec, real quantities)
- Limit at the real buy price +4.9%: filled in 14 of 30; gross −9,678 → +5,804 (**+15,483**). Per day: 7 Dec −689, 8 Dec −5,142, 9 Dec −2,584, 10 Dec +23,897.
- This looks better than the 10-lot replay only because the live size was 1 lot on 7 Dec, 10 on 8 Dec and 20 on the two choppy days (9, 10 Dec), where a target helps. It is the same finding.
- 10 Dec 10:34 CE (user sold by hand at 191.00, +3,650): the limit 197.45 would have filled 23 s later (+12,035).

## Built: S1_FADE_V5 (paper only)
- `app/modules/strategies/s1_fade_v5.py`: copy of V2's setup; `target_price` (ceil to 0.05), `target_filled` (LTP ≥ limit + `S1V5_TARGET_THROUGH` 0.05), `price_exit` (target, else 30% stop). No T1 half-exit, trailing or T2. Checked on every live tick and on the 30 s snapshot BEFORE wall collapse. Exit reason `profit_target_exit`, fill type limit, one sell order.
- Settings `S1V5_PROFIT_TARGET_PCT=0.049`, `S1V5_TARGET_THROUGH=0.05` (+ V2's setup values). Registry: experiment of S1_FADE, compared with S1_FADE_V2. Not in live `SUPPORTED_STRATEGIES`.
- The re-entry pause counts from the actual sale, so after an early target V5 can re-enter sooner than V2: its entries differ from V2's (57 vs 52 trades). Compare the day's total.
- Engine hooks: `_detect_s1v5`, target override in `_enter_trade`, V5 branch in `_evaluate_exits` and `_price_exit`, `profit_target_exit` in `_close`'s limit-fill map. `StrategyRules.profit_target_pct` for the page. Tests `tests/test_s1_v5.py` (24).
- What to watch on paper: whether choppy days keep outnumbering big-move days. If V5 beats V2 for 2-3 weeks the natural next test is the target only when the market is quiet (already inside S8's QUIET playbook).

## Day stop on every strategy (user rule, same evening)
User: "Tighten the daily loss cap to about ₹1,000 per lot ... add this to every strategy, including the live ones. This is the rule should be followed."
- Paper: `DAY_STOP_LOSS_PER_LOT` (.env, default 1000). `engine.day_stop_hit()` in `_can_enter`: once a strategy's closed trades of the day are down ₹1,000 × its lots (net of charges) it takes no new trade that day. Independent of `ENFORCE_STRATEGY_LIMITS`. An open trade is not closed by it. Logged once; daily report line "Day stop: X took no new trade after HH:MM"; `StrategyStats.day_stop_loss` / `day_stopped` → red pill on the pages.
- Live: `LiveConfig.daily_loss_cap` = min(`LIVE_MAX_DAILY_LOSS`, ₹1,000 × `LIVE_LOTS`); urgent Telegram "Live day stop reached" when a close crosses it; `/status` shows it; Live page banner. Server `.env` set to `LIVE_MAX_DAILY_LOSS=20000` the same night (20 lots), so the rule holds even before the new code is deployed.
- Effect on the 8 days with ₹1,000 per lot on EVERY strategy, as tested on 10 Dec (`e_daystop.py`, 10 lots = ₹10,000 stop; S7 is pinned to 1,000 in that script). Since 11 Dec S7 has its own ₹2,000 per lot: see its second row and the section below.

| Strategy | no stop | with stop | change | days better / worse |
|---|---|---|---|---|
| S1_FADE | −22,048 | −8,182 | +13,867 | 2 / 0 |
| S1_FADE_V2 (live) | +26,278 | +46,105 | +19,827 | 2 / 0 |
| S1_FADE_V3 | +79,488 | +97,531 | +18,043 | 1 / 0 |
| S1_FADE_V4 | +99,716 | +71,793 | **−27,922** | 0 / 1 (8 Dec +14,102 → −13,820) |
| S1_FADE_V5 | +14,899 | +17,584 | +2,685 | 1 / 1 |
| S7_EXPIRY_SCALP at ₹1,000 per lot (10 Dec test; no longer the setting) | +86,451 | +42,392 | **−44,059** | 0 / 1 (1 Dec +33,969 → −10,089) |
| S7_EXPIRY_SCALP at ₹2,000 per lot (its own stop since 11 Dec) | +86,451 | +86,451 | 0 | never reached (1 Dec was down 16,602 after two losers, then +50,572) |
| S8_ADAPTIVE (as built on 10 Dec) | +91,678 | +91,678 | 0 | never reached |
| S8_ADAPTIVE (11 Dec, with the 2-minute confirmation rule) | +86,205 | +86,205 | 0 | reached once, on 9 Dec, by the last trade of that day |
| S2 / S3 / S4 / S6 | no change | | | |

- "Never made a day worse" was true for V2 (the test behind the recommendation) and was NOT true for V4 and S7 at ₹1,000 per lot: both had a day where early losses were followed by the day's big winner. S7 was the structural case: one 20% stop at full size is about ₹1,000 per lot, so the common stop ended S7's day after its first losing trade. Told to the user; on 11 Dec they gave S7 its own ₹2,000 per lot (below). V4 keeps ₹1,000 (the user has not asked to change it).
- Other stop sizes on V2: 500/lot −2.6k (2 days worse), 800-1,000 +19.8k, 1,200-1,500 +15.7k, 2,000 +6.5k.

## S7's own day stop: ₹2,000 per lot (user decision, 11 Dec 2026)
User: "For expiries ... keep 2000 per lot as a day stop. Yeah, and test it ... Only for S7 expiry scalp."
- Code: `S7_DAY_STOP_LOSS_PER_LOT = 2000.0` in `strategies/config.py`; `cfg.day_stop_per_lot(strategy)` returns it for S7 and `DAY_STOP_LOSS_PER_LOT` for everyone else (`DAY_STOP_LOSS_PER_LOT=0` switches all off, S7 included; S7's own 0 switches only S7 off). S8's expiry-morning playbook and live trading are NOT affected (S8 trades that playbook at half size against its ₹10,000 stop, which is already ₹2,000 per lot actually traded).
- S7's trades with no day stop, 10 lots (`f_s7_daystop.py`): 1 Dec 11:03 PE −10,089 (20% stop; −1,009 per lot), 11:26 PE −6,513 (10-min cap), 12:05 CE +50,572 → day +33,969. 8 Dec −520, +30,828, +6,291, +15,883 → +52,482.

| S7 day stop per lot | 1 Dec | 8 Dec | Total |
|---|---|---|---|
| 500 to 1,000 | −10,089 (1 trade) | +52,482 | +42,392 |
| 1,010 to 1,660 | −16,602 (2 trades) | +52,482 | +35,879 (worse than 1,000: takes the second loss, still misses the winner) |
| 1,661 and up (2,000; 2,500; 3,000; none) | +33,969 (3 trades) | +52,482 | **+86,451** |

- Confirmed three ways: the research harness, the official `scripts/replay.py --set S7_DAY_STOP_LOSS_PER_LOT=...`, and an independently written script (two check agents): identical trades and totals.
- What 2,000 allows: about two fully stopped trades (a full stop cost ₹1,009 per lot at the premiums seen, 44-71; it reaches ₹2,000 per lot in ONE trade at a premium of about 154). Worst case of a day at 10 lots, since the stop only blocks NEW entries: just under −20,000 and then one more full stop ≈ −30,000 (with ₹1,000: ≈ −20,000; with no day stop: up to 8 entries fit in 09:45-12:30).
- **The stop was never reached on the recorded days, so the test shows that 2,000 does no harm; it cannot show it protecting anything.** Margin on 1 Dec: the day was at −1,660 per lot (83% of the stop) before the winner.
- **Data caveat (found by the review, confirmed in `g_dec1_gap.py`).** The 1 Dec recording is partial (10:41-12:17), has no bid prices, and ends in two gaps (12:09:21 → 12:14:38 → 12:17:15). The winning trade's 10-minute cap fell inside the last gap; the replay sold it on the file's last snapshot at 134.97 (+50,572). The option printed 77.95 at 12:14:38: sold there the trade is +13,327 and the day **−3,276, not +33,969**. So S7's two-day total is somewhere between **+49.2k and +86.5k**, and the gain of 2,000 over 1,000 on that day between +6.8k and +44.1k. 2,000 is better than 1,000 in both cases; the size of the benefit is not known. The same trade at half size is in S8's result (1 Dec +22,718, or +4,095 priced before the gap).
- Sample: 7 trades on 2 expiry days, one of them partial. Next expiry: Tue 15 Dec.
