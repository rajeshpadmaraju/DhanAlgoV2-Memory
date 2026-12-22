# Previous day high / low (PDH / PDL) on our recorded December days (22 Dec 2026)

The user's idea (22 Dec, from the Replay chart's "Prev day H/L/C" lines): trade when NIFTY reaches yesterday's high or low. Tested on our own ticks, 3-21 Dec 2026 (13 days; 1-2 Dec have no ticks). `research/pdh_pdl_2026-12-22/` (`run.py`, `summary.py`, `results.json`).

Method: first touch of PDH and of PDL each day, 09:16-15:00, by tick. ATM option of the recorded chain's expiry, prices from the option ticks (all 294 fills), +0.5% buy / −0.5% sell like paper, Dhan charges, 5 lots of 65. Bounce = the level holds (from below at PDH → PE, from above at PDL → CE; gap days the other way); break = the opposite option. Entry at the touch, or after a 1-minute close confirming bounce/break (within 15 min). Exits: 15/30/60 min, 15:15, NIFTY points stop/target 15/30 and 20/40.

**13 touches on 13 days** (8 PDL, 5 PDH). After the touch NIFTY went through the level in 9 of 13 at 15 min, 8 at 30 min, 7 at 60 min: a coin flip. Average 30-min move −0.2 points.

| Version (5 lots, after charges) | Trades | Won | Net |
|---|---|---|---|
| Bounce, at the touch, sell after 60 min | 13 | 5 | +33,439 |
| Bounce, confirmed, sell after 60 min | 11 | 5 | +39,580 |
| Bounce, at the touch, sell after 15 min | 13 | 3 | +21,965 |
| Bounce, at the touch, hold to 15:15 | 13 | 5 | −40,698 |
| Break, at the touch, hold to 15:15 | 13 | 7 | +11,993 |
| Break, confirmed, sell after 60 min | 12 | 5 | −39,600 |
| NIFTY-points stops/targets (any) | 11-13 | 2-6 | −27,000 to +5,900 |

- **Every positive version is two trades:** the bounce results come from 4 Dec PDL (+48k / +53k, NIFTY bounced 250 pts) and 15 Dec PDH (+26k / +46k, 15 Dec expiry). Without its best two trades every version loses (bounce 60 min −66k, bounce 15 min −52k, break 15:15 −44k).
- 24 versions tried on 13 events: the best of them is what chance alone would give. No edge shown; not built as a strategy.
- If revisited: needs the two-year 1-minute data (on the user's request only, see the five-year rule), and something extra at the touch (OI wall at the level, time of day, gap or not).

## OI wall at the touch (22 Dec, the user's follow-up) — `wall.py`, `wall_reverse.py`

Wall as the engine's `_identify_walls`: touch from below → call OI on strikes above spot, from above → put OI below spot, at the last 30 s snapshot before the touch. "Wall at the level" = one of that side's top-3 OI strikes is within 50 points of the level (also tried: the biggest only, growing or falling over 10 minutes).

- **The usual reading fails:** bounce when there is a wall loses in every version (top-3 wall: 7 touches, −6k to −71k; biggest wall: 2 touches). Break when there is no wall loses in every version too (6 touches, −16k to −86k).
- **The data says the reverse:** with a top-3 wall at the level NIFTY went through it 6 of 7 at 15 and 60 min (+45 pts on average after 60 min); without one it came back 5 of 6 at 60 min (−80 pts).
- **Reverse rule** (wall → break, no wall → bounce), at the touch, sell after 60 min: 13 trades, 11 won, +142,866; without the best one +89,498, without the best two +43,468. (Corrected later the same day: 2 Dec's high was 25,813.85, not 25,717.95; with it +159,142, 11 of 13; the tables above still use the wrong 3 Dec PDH.) Every timed exit positive (15 min +96k, 30 min +117k); points stop/targets about zero; confirmed entries a bit weaker.
- **Not proven:** the rule was read off these same 13 touches after trying several wall versions both ways. 4 Dec and 15 Dec (both "no wall → bounce") are again the two biggest trades. Needs a test on data it was not chosen on: the 1-minute option history has OI for ATM ±10 strikes (2022-2026), so it can be checked there, on the user's request (five-year rule).

## Out-of-sample check on the 1-minute history (22 Dec, the user asked) — `history.py`, `results_history.txt`

Rule frozen as above. NIFTY from Dhan's 1-minute candles (`data/server/nifty`, copied from the server); touch = first candle 09:16-14:59 reaching the level; wall from the option history's OI (ATM ±10 strikes) at the minute before the touch; ATM bought at the next minute's open +0.5%; 5 lots of 65; charges.

| Wall rule (wall → break, no wall → bounce) | Touches | Won | 15 min | 30 min | 60 min | 15:15 |
|---|---|---|---|---|---|---|
| 2025 | 188 | 38-41% | −1,81,994 | −1,25,366 | −89,638 | −5,74,011 |
| 2026 Jan-Nov | 168 | 49-54% | +89,562 | +1,40,476 | +1,25,436 | −2,31,336 |
| 2026 1-15 Dec | 10 | 30-50% | −18,866 | −28,839 | −14,961 | −1,00,152 |

- NIFTY after the touch: 2025 no difference (wall: through 55% at 60 min, no wall 56%); 2026 Jan-Nov the pattern is there (64% vs 44%). One year for, one against.
- 2026 Jan-Nov at 60 min: +747 a trade, +16,515 without the best two. Points stops/targets lose in both years; holding to 15:15 loses badly in both.
- Plain bounce/break and the usual reading also lose in both years (bounce 60 min 2025 −50.6k, 2026 −246k).
- **Why the history loses on the same December days:** on 3 Dec PDH and 4 Dec PDL the wall rank flips between sources, because NIFTY was a few points either side of the strike at the level (4 Dec: 25,506 at 10:04 → 25,500 put counts, rank 2, break, −34.7k; 25,486 at the 10:05:17 snapshot → it does not, rank 5, bounce, +53.4k). The two best recorded trades depend on that detail.
- Also found: the option history's spot column misses some 09:15 highs (2 Dec: 25,717.95 against Dhan's 25,813.85). Use Dhan's candles for day highs/lows.
- **Verdict: not an edge.** Not built. If revisited: a wall definition that does not depend on which side of the strike NIFTY is (e.g. OI at the strikes within 50 points of the level, both sides), tested on 2025 first.

## Wall that ignores which side of the strike NIFTY is (22 Dec, the user asked) — `wall2.py`, `results_wall2.txt`

Fixed before looking: all strikes within 500 points of NIFTY (both sides of the price; the recorded chain cut to the history's width), call OI for a touch from below, put OI from above; wall = a strike within 50 points of the level among the 3 biggest. Rule unchanged (wall → break, else bounce).

- **Stable now:** ticks and history give the same answer on all 9 shared touches (4 Dec: rank 2 vs 1, both a wall).
- **But it loses everywhere**, recorded days included. At 60 min: recorded 3-21 Dec −20,121 (13), 2025 −2,79,287 (188), 2026 Jan-Nov −1,33,843 (168). Every exit negative in every period.
- A wall by this definition is at the level on 71-74% of touches, and NIFTY goes through about as often with or without one (2025 60 min: 54% vs 57%; 2026: 59% vs 51%).
- The usual reading (wall → bounce) is mixed: 2025 60 min +24,564, 2026 −1,39,000; hold to 15:15 2025 −5.6 lakh, 2026 +2.3 lakh.
- **Verdict: the earlier recorded-day result was a measurement artefact; the touch of yesterday's high/low with or without an OI wall shows no edge in 2025 or 2026.** Closed.

## Built as paper strategies A1-A6 (22 Dec, the user asked: "Build these paper strategies and make name like A1")

The user chose to paper-trade the reverse wall rule (wall → break, no wall → bounce) with the app's own wall definition, after being told it failed the 2025 history check. Code: `app/modules/strategies/a_levels.py`, tests `tests/test_a_levels.py` (28). Not committed or deployed yet.

| Id | Entry / exit |
|---|---|
| A1_LEVEL_WALL_60M | at the touch, sell after 60 min |
| A2_LEVEL_WALL_30M | at the touch, 30 min |
| A3_LEVEL_WALL_15M | at the touch, 15 min |
| A4_LEVEL_WALL_CONFIRM | after a confirming 1-minute close within 15 min of the touch, 60 min |
| A5_LEVEL_WALL_PTS15 | at the touch, NIFTY stop 15 / target 30 points |
| A6_LEVEL_WALL_PTS20 | at the touch, NIFTY stop 20 / target 40 points |

- Yesterday's high/low from Dhan's 1-minute candles (NIFTY history file), else the market context's snapshot summary. Touch on the 30 s snapshot or a live NIFTY tick in between (the offline replay now feeds the recorded NIFTY ticks: `run_replay(nifty_ticks=...)`, `load_nifty_ticks`). Wall from the snapshot before the touch. Everything sold at 15:15; one trade per level per day; max 2 open; day stop ₹1,000/lot; no entry on expiry afternoon (shared rule). A2-A6 are trial versions of A1 (out of the combined totals). Not in the live broker's supported strategies.
- Bug found while checking: `Snapshot.epoch` is the chart clock (unix + 5:30), not unix time; the module reads the time from `snap.ts`. Tests use chart-clock epochs (16 fail with the old code).
- Engine replay of 3-21 Dec (10 lots, recorded ticks): A1 13 trades, 11 won, +3,22,410 (≈ +1.61 lakh at 5 lots, backtest +1.59 lakh, same break/bounce call on every touch); A2 +2,39,064; A3 +1,56,238; A4 12 trades +2,60,066; A5 +8,258; A6 +30,607. In-sample: these are the days the rule was read from.

## Backtest of A1-A6 as built (22 Dec, the user asked: "backtest these") — `a_strategies.py`, `results_a_strategies.txt`

Same rule and limits as the code: one trade per level per day, no entry from 13:00 on expiry day, day stop ₹1,000/lot, 15:15 exit, A4 = entry after the first 1-minute close on the expected side within 15 min. 1-minute history (Dhan NIFTY candles, option history OI at the minute before the touch), **10 lots** (the server's paper size), 0.5% slippage each side, Dhan charges. Points exits checked on minute closes.

| | 2025 | 2026 Jan-Nov | 2026 Dec 1-15 (history) | recorded 3-21 Dec (engine, ticks) |
|---|---|---|---|---|
| A1 60 min | −67,594 (177, 40%) | +2,38,430 (155, 51%) | −40,295 (9) | +3,22,410 (13, 11 won) |
| A2 30 min | −1,96,578 | +3,28,125 | −56,498 | +2,39,064 |
| A3 15 min | −3,37,011 | +1,92,827 | −37,260 | +1,56,238 |
| A4 confirmed, 60 min | +2,32,984 (141, 45%) | +2,07,719 (139, 50%) | +18,626 | +2,60,066 (12) |
| A5 15/30 pts | −3,56,019 | −79,985 | −42,456 | +8,258 |
| A6 20/40 pts | −2,75,718 | −48,084 | −39,487 | +30,607 |

- **A4 is the only one positive in both years, but on a few days:** 2025 without April 2025 (tariff crash month, +2.65 lakh) is −31,860; without its best 5 days 2025 −2.46 lakh, 2026 −1.53 lakh. Positive in 12 of 24 months. Max drawdown 2.74 lakh.
- A1/A2/A3 swing year to year (2025 loses, 2026 wins); all lose without their best 5 days except A2 2026 (+40,911). A5/A6 lose in every period of the history.
- **History and recordings disagree on 3 and 4 Dec**: the history's OI (ATM ±10, minute bars) reads a top-3 wall → break, −53,521 and −69,318; the recorded snapshots read no wall → bounce, +76,942 and +1,08,877. One trade per day decides the month, and which way it goes depends on the OI source.
- **Verdict: no proven edge.** Stays paper; nothing to promote.

## Versions of A4 (22 Dec, the user asked: "backtest different versions of A4 and see what could be best") — `a4_versions.py`, `results_a4_versions.txt`

Same history and limits as `a_strategies.py` (10 lots). One change at a time from A4 as built, then a 1,200-version grid (rule: reverse / usual / always break / always bounce / first confirmation either way × confirm window 5/10/15/30 min × buffer beyond the level 0/5/10/20 pts × hold 15/30/60/90 min or 15:15 × NIFTY stop none/20/30), ranked on 2025 only, checked on 2026 Jan-Nov.

- **A4 as built:** 2025 +2,36,064, 2026 +2,07,719; without the best 5 days −2.43 lakh / −1.53 lakh.
- **No version holds up:** 94 of 1,200 are positive in both years, **none** stays positive in both without its best 5 days. The 50 best on 2025 were positive in 2026 only 6 times (12%), worse than the rest (236/1,150, 21%): doing well in 2025 does not predict 2026.
- **Only the reverse rule (A4's) survives as a family:** median 2025 +77,584 / 2026 +25,767, positive in both for 35% of its versions; usual, always-break, always-bounce and first-confirmation are positive in both for 0-3%.
- Single changes: confirm within 5 min +3.22 / +2.13 lakh (small gain, same days). Wall within 25 pts of the level (not 50) is the strongest: 2025 +5,56,824 (9 of 12 months, −10,818 without the best 5 days), 2026 +2,41,723 (−1.24 lakh without them); found by looking at both years, so not a test. Hold to 15:15, the usual rule, top-1/top-2 walls and 100-pt walls all lose.
- **Verdict: no best version; A4 as built is already near the top and its result rests on a few days.** Possible next check if wanted: wall within 25 pts on 2022-2024 (unseen).

## A4 on 2022-2024, unseen (22 Dec, the user asked) — `a4_holdout.py`, `results_a4_holdout_spot.txt`

**VOID — not real data; the user rule is real data only. Do not use these numbers.** Lead fixed before looking: A4 with the wall within 25 pts. NIFTY for 2022-2024 from the option history's spot column (Dhan's exact candles for those years are not stored; the download is refused in market hours). **First pass, rough:** the spot column puts yesterday's high/low a few points off on ~180 of ~190 touches a year and flips the wall call on 16-20 touches a year; on 2026 it turns A4 as built from +2.08 lakh (Dhan candles) to −55,338, so it is not good enough to settle this.

| 2022-2024, spot column, 10 lots | n | net | w/o best 5 days | months + |
|---|---|---|---|---|
| A4 as built | 466 | −2,44,490 | −6,52,478 | 16/36 |
| LEAD: wall within 25 | 440 | −3,23,976 | −7,54,125 | 17/36 |
| confirm within 5 min | 423 | −4,40,783 | −8,01,435 | 15/36 |
| wall 25 + confirm 5 | 380 | −4,51,253 | −8,15,140 | 16/36 |
| opposite rule / always bounce / always break | | −12.3 / −2.2 / −10.4 lakh | | |

Every version loses in 2022 and 2023; only A4 as built (+22,169) and always-bounce (+29,022) are positive in 2024. The spot-column run was far off: with real candles the same versions differ by up to ₹4L a year (A4 as built 2022: −1.04 lakh spot vs +1.26 lakh Dhan).

### A4 on 2022-2024 with Dhan's exact candles (22 Dec, 15:47) — `a4_holdout.py --dhan`, `results_a4_holdout_dhan.txt`

Real data: Dhan 1-minute NIFTY candles downloaded on the server after 15:40 (2022: 252 days, 2023: 245, 2024: 248, all `src=dhan`), stored in `data/server/nifty/`. Option prices and OI from the option history. 10 lots, after charges. Lead (wall within 25 pts = built A4 V2) fixed before looking.

| 10 lots | 2022 | 2023 | 2024 | 2022-2024 | w/o best 5 days (3 yrs) | months + |
|---|---|---|---|---|---|---|
| A4 as built (wall 50) | +1,25,691 | −2,96,129 | −2,94,738 | −4,65,176 | −8,59,627 | 12/36 |
| **LEAD wall 25 (V2)** | +1,58,809 | −47,871 | +1,50,814 | **+2,61,752** | −1,32,698 | 20/36 |
| confirm 5 min (V1) | +1,12,329 | −3,36,247 | −6,07,059 | −8,30,976 | −11,66,344 | 11/36 |
| wall 25 + confirm 5 | +1,35,095 | −79,716 | −1,58,168 | −1,02,789 | −4,36,740 | 17/36 |
| control: opposite rule | −4,62,273 | −72,109 | −4,30,956 | −9,65,338 | | 12/36 |
| control: always bounce | +1,16,733 | −1,52,714 | +42,627 | +6,646 | −3,97,711 | 17/36 |
| control: always break | −5,08,514 | −1,96,031 | −5,69,223 | −12,73,767 | | 12/36 |

Without each year's 5 best days the lead loses every year: 2022 −1,20,274, 2023 −2,08,533, 2024 −2,10,327. Worst drawdown 3.96 lakh; January 2024 alone −1.84 lakh.

**Verdict: not proven.** The 25-point wall is the only version positive over 2022-2024 and it beats A4 as built and always-bounce in every year, so the narrow wall holds up as the better reading. But it lost in 2023, it is a loss without its best 5 days in each of the five years 2022-2026, and over 2022-2024 it beats always-bounce by about ₹85k a year at 10 lots on a 3.96 lakh drawdown. A4 as built loses 4.65 lakh on 2022-2024: its 2025-2026 result does not hold. The opposite (usual) rule loses heavily in all three years, which supports the reverse rule over the usual one. A1-A6 and A4 V1-V6 stay paper only.

## Built A4 V1-V6 as paper strategies (22 Dec, the user asked: "A4 versions like v1, v2 ... build it for the above scenarios")

One change each from A4, from the single-change table of the A4 versions backtest. Trial versions of A4 (`experiment_of` A4, out of the combined totals), paper only, badge "A4 V1" ... "A4 V6".

| Id | Change |
|---|---|
| A4_CONFIRM_5M_V1 | confirming close within 5 min (not 15) |
| A4_WALL_25_V2 | wall within 25 pts of the level (not 50) |
| A4_HOLD_30M_V3 | sold after 30 min |
| A4_HOLD_1515_V4 | held to 15:15 |
| A4_TARGET_30_V5 | NIFTY 30 pts for the trade, else 60 min |
| A4_OPPOSITE_V6 | wall → bounce, no wall → break (signals A_PDx_BOUNCE_WALL / A_PDx_BREAK_NOWALL) |

Code: the touch is shared; each strategy makes its own call on it (`a_levels.call_for`; the touch keeps the approach side's strikes ranked by OI). Tests `tests/test_a4_versions.py` (10); full suite 1,181 passed. Engine replay 3-21 Dec (10 lots): A1-A6 unchanged; V1 11 trades +2,52,169; V2 13 +2,12,732; V3 12 +1,65,569; V4 12 +97,054; V5 12 +97,437; V6 9 trades, 1 won, −2,03,602. 2022-2024 with Dhan's exact candles: see the section above — V2 +2.62 lakh over three years but a loss without its best 5 days in every year; A4 as built −4.65 lakh.

## The BUILT strategies through the real engine on 2025-2026 (22 Dec, the user asked: "check this version backtest, what's coming with our developed strategy") — `engine_history.py`, `engine_vs_research.py`, `results_engine_vs_research.txt`

Every minute of the history became two engine snapshots (hh:mm:01 open prices with the minute before's OI, hh:mm:59 close prices with this minute's OI) and two NIFTY ticks (the minute's high and low at hh:mm:30), all real Dhan data (NIFTY candles + option history). `run_replay` with all 12 A strategies, 10 lots, per day.

- **Bug found in the built code (all 12 A strategies, also the A1-A6 already on the server):** the approach side was fixed on the FIRST snapshot of the day (~09:15:01, the opening price), not where NIFTY was just before 09:16. On days NIFTY opened on one side of a level and was on the other by 09:16 (e.g. 27 Mar 2025: open 23,434 below PDL 23,451.7, 23,452.7 at 09:15:59) it bought the wrong option (PE for a bounce from above). Fixed in `a_levels.observe` (sides wait for 09:16); test `test_the_side_is_read_at_0916_not_at_the_open`. Before the fix the engine made A4 2025 −15,784 / V2 +3.03 lakh; after it, it matches the research.
- **After the fix the built V2 matches the research backtest:** 2025 +5,55,544 (research +5,56,824), 2026 Jan-Nov +2,05,098 (+2,41,723); same trades and direction on 270 of 271 days; 2 days only in the research (+34,922).
- Built V2 by year: 2025 141 trades 46% won, 9 of 12 months up, −12,101 without the best 5 days, drawdown 2.28 lakh; 2026 Jan-Nov 135 trades 44% won, 7 of 11 months up, −1.60 lakh without the best 5 days; Dec 1-15 −15,275. April 2025 alone +2.81 lakh.
- Other built versions (engine, 2025 / 2026 Jan-Nov): A4 +2.35 / +1.69 lakh; V1 +3.14 / +1.75; V3 +1.13 / +2.38; V4 −8.15 / −1.97; V5 −1.65 / +2.33; V6 −1.52 / −4.90; A1 −69k / +1.28; A2 −2.27 / +2.43; A3 −3.35 / +1.28; A5 −2.93 / −1.54; A6 −3.03 / −91k.
- Recorded 3-21 Dec engine replay unchanged by the fix.
