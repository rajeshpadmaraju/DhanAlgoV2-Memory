---
description: Tick-by-tick study of S1_FADE_V2 exits (1-9 Dec 2026): what would have exited better
---
# Exit study, S1_FADE_V2, 9 Dec 2026 (analysis only, nothing implemented)

User's question: losers often bounce back after going negative; could a different exit (e.g. negative after 2 min → limit just above the buy price) have ended them in profit? Why do we always exit on wall collapse?

Data: engine replay of V2 (10 lots) on 1, 2, 3, 4, 7, 8, 9 Dec = 45 trades; tick LTP paths for the 37 trades of 3, 4, 7, 8, 9 Dec (ticks-DATE.csv.gz, ~1 tick/s per contract); 1-2 Dec only 30 s snapshots. Entries held fixed; market sells = LTP×0.995 − 0.10; limit sells fill only when LTP trades 0.05 above the limit. Scripts: `research/exit_study_2026-12-09/` (get_trades → paths → describe / sim / sim2 / sim3 / drift).

## Facts
- 43 of 45 exits are wall_collapse_exit (median hold ~6 min): the OI check fires long before T1 +40% or the 30% stop.
- 37 tick trades: 19 winners +116,724, 18 losers −79,222, net +37,503.
- The exit signal is right on a 10-15 min view: 10 min after it the option is lower in 21/35 cases (mean −4.3%), 15 min: 24/35 (mean −4.8%). In the first 1-3 min there is no drift, only noise: best price within 3 min median +3.6%, worst −3.2%.
- Losers: 10/18 went ≥2% down and came back above entry during the trade; after the exit 9/18 were back above entry within 5 min, 12/18 within 30 min. Winners: 10/19 also dipped ≥2% first, 6/19 dipped ≥5%.

## Rule families tested on top of today's exits (change in net over the 37 trades; baseline +37,503)
- Profit target +2..20%: 0/10 better (median −31.5k). Trailing stops: 0/12 (median −35k). Tighter stop −2..20%: 1/10 (median −22k). These cut the big winners / get whipsawed.
- "Once d% down, limit at entry+c": 1/20 better (median −14.9k). "Negative after n min → limit at entry+c" (user's idea): 4/12 (median −8.3k; 1 min is −41k, 5 min/+2% is +9.3k but −8.8k on 7 Dec). Winners that start negative get sold at breakeven.
- Time stop: 8 min +13.5k but 5 min −16.6k, 10 min +3.7k (fragile). Early cut at 1-3 min: 1/9.
- Ignore wall collapse (target/stop/max hold only): 11/48 better, median −16.7k.
- At the wall-collapse signal while LOSING, wait for a bounce to entry+c (stop below the signal price, max wait): 59/84 better, median +5.9k; short waits (2-3 min) best, 10 min negative.
- **Refined: wait only when the trade is ≤ ~3% below entry at the signal** (6 of 7 such trades bounced to entry+1% within 3 min; 0 of 7 trades that were >3% down did): 108/108 settings better (+0.4k..+24.4k, median +14.4k). Pick: max 3% down, limit entry+1%, wait 3 min, stop 5% below the signal price → +58,224 vs +37,503 (**+20,721**; 03 +3.2k, 04 +7.9k, 07 +2.0k, 08 0, 09 +7.7k); 9 trades touched: 8 bounce fills (29-115 s), 1 timeout (−2.9k); winners 19→27 of 37. Leave-one-day-out: +17,750. On 1-2 Dec (30 s data): 1 trade touched, −2,005.
- Winning at the signal → keep with a trailing stop: 19/20 better, median +17.5k, but uneven (4 Dec +35k, 7 Dec −14k). Not recommended yet.
- Nothing tested fixes the big losers (−7k..−13k each: 03 11:49, 04 11:45, 07 13:03, 08 11:01, 08 12:52, 09 12:47): they are already 5-10% down when the signal fires and do not bounce.

## Caveats
37 trades / 5 days; the 3% filter was found by looking at these trades (in-sample; LODO only covers the parameter choice). Entries fixed (a 3-min later exit also delays the 15-min re-entry pause). Limit fills for 1300 qty assumed. Cost when no bounce: up to ~5% of premium more (≈ ₹6.5k at 10 lots, ₹13k at 20).

## Proposed next step (awaiting the user's decision)
Run the refined bounce exit as a paper-only experiment copy next to V2 (V2 itself is live at 20 lots, so changing V2 changes real orders), compare for 1-2 weeks.

## 10 Dec follow-up: V3 checked on ticks through the engine, with entry drift, and at 9 Dec LIVE prices
User asked: test on the second-by-second data and on the live trades, and account for the next entry moving when the exit is later.
- Tick-level ENGINE replay (`research/exit_study_2026-12-09/tick_replay.py`: recorded ticks fed through `apply_tick_price` between the 30 s snapshots; 10 lots). V2 reproduces the real paper day (9 Dec −14,723).

| Day | V2 | V3 (pause from signal, as built) | V3 if the pause counted from the later sale (drift) |
|---|---|---|---|
| 3 Dec | +23,546 | +26,738 (+3,192) | +14,593 (−8,953) |
| 4 Dec | +19,039 | +26,927 (+7,889) | +23,839 (+4,800) |
| 7 Dec | +12,320 | +14,273 (+1,953) | +13,961 (+1,641) |
| 8 Dec | −2,050 | −2,050 (0) | −2,050 (0) |
| 9 Dec | −14,723 | −6,971 (+7,753) | −30,135 (−15,412) |
| Total | +38,132 | +58,918 (**+20,786**) | +20,207 (−17,925) |

- Drift is real and large but it is luck of which later trades get taken (9 Dec: late sale at 11:41 pushes the pause past V2's 11:53 winner; it then takes 11:56 CE −14.4k, 12:37 −9.8k, 12:55 −7.5k). That is why V3 counts the re-entry pause from the SIGNAL: the wait is ≤ 3 min, the pause 15 min, so V3 is flat long before the pause ends and takes exactly V2's entries (also true live: the "another live position is open" block has cleared).
- 9 Dec at LIVE prices, 1300 qty (`live_9dec.py`; live buy prices; algo market sells = signal LTP × 0.9985, measured on that day's six real algo sells; limit filled when a tick prints 0.05 above it): actual (algo + 2 hand sells) net **+17,236**; V2 algo alone ≈ **−14,657**; V3 algo alone ≈ **−2,590** (+12,067 vs V2 alone). V3 per trade: 11:17 +1,409 (was −3,168), 11:35 −8,927 (was −5,501, no bounce), 12:30 +2,021 (was −1,446), 13:52 +2,150 (hand sale got +528). The 12:47 trade (−24,140 by the algo, 8.4% down at the signal) is not helped by V3; only the user's 12:59 hand sale saved it. V3 + that one hand sale ≈ +23,476.

## 10 Dec follow-up 2: could the WINNERS have been sold higher? (analysis only)
User asked: did the option go above our sell price before/after the sale, did wall collapse make us exit too early, would a tweak add profit (9 Dec live trades).
- 9 Dec live (1300 qty), price after the algo's sale: 10:30 PE sold 186.01 → 203.60 three minutes later (+22.9k left); 11:53 PE sold 161.68 → 173.75 in 5 min, 179.00 in 15 (+22.5k); 13:29 CE sold 207.66 → never higher in 15 min, fell to 193.50 (exit was right, saved 18.4k). Before the sale the peaks were only 1.8k-5.8k above the sale price. Highs "to 15:00" (PE 210 at 13:47, CE 262-295 at 14:39) are hindsight: the same options were 5-10% lower in between.
- Across the 19 trades that were in profit at the wall-collapse signal (tick days): 3 min later the option is higher in 12/19 (median +3.2%), 10 min later lower in 12/19 (mean −3.9%). So the edge is only in the first ~3 minutes.
- Winner rules tested on top of V3 (37 trades, 10 lots; V3 = +58,224): trail from the best price 23/25 settings better (median +14.9k); limit r above the signal price with a stop z below 64/64 better (median +18.6k); hold X min with a floor 16/20; sell half + trail the rest 16/16 (median +9.7k). Best wait is 2-3 min; 10 min is worse.
- Concentration: trail/hold rules owe +20.8k to ONE trade (4 Dec 13:33, option +20% in 5 min); "trail 3% 3 min" without it is +3.3k and its median trade is −675. The limit rule is not outlier-driven: **limit 3% above the signal price, stop 3% below, max 3 min** = +32,321 (13 better / 6 worse, biggest gain +6.0k, biggest loss −4.9k, +26.4k without its best trade). 7 Dec is negative under every setting (−6.9k for this one). Without the 4 Dec outlier, 108/125 settings still beat V3 (median +11.1k).
- Leave-one-day-out over all 125 winner settings: +9,284 vs V3 (4 Dec −3.6k, 7 Dec −9.8k, others positive): weaker than in-sample.
- 9 Dec at live prices, 20 lots, the limit +3%/stop 3%/3 min rule on the three algo-sold winners: +5,593 (10:30 +7,917, 11:53 +5,554, 13:29 −7,878).
- Proposed (not built): add as change 2 in paper V3 with its own exit reasons and an on/off setting, so each change's effect is visible.
