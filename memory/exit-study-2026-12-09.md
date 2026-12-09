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
