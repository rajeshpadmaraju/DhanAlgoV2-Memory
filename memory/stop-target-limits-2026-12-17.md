# Fixed stop and target on this week's and the last 10 days' trades (17 Dec 2026)

Two questions of the user, both answered on our own live ticks and checked by independent agents against the raw files.

## 1. +2% target, −5% stop from the buy, nothing else (14–16 Dec) — research/target2_stop5_2026-12-17
- The 9 real S8 trades, same buys: −34,403 → −15,045 (checker: −14,105, same 4 targets and 5 stops; only the stop's sale price differs). Almost all from 14 Dec (20 lots).
- **But built into the bot** it would not have hit the day stop on 14 Dec and would have kept buying: about −36,200 for the week, no better than reality (reviewer's estimate at real sizes; range −29,945 to −38,430).
- Paper in the engine, extra trades included, 3 days: S8 −12,095 → −20,375 (won 8 of 18) · S15 the same trades as S8 · S17 +15,270 → −1,501 (won 18 of 25). 14 Dec is simulated for S15 and S17 (they started 15 Dec): on 15–16 Dec only, S15 +12,077 → −3,977, S17 +5,880 → +2,763.
- A win nets about 1,200, a loss 3,000–3,400: about 73% of trades must win.

## 2. Stop and target as outer limits, the strategies' own exits kept (3–16 Dec, all strategies except S6) — research/limits_10days_2026-12-17
72 stop/target pairs, real engine, 10 lots, today's day stop. Replay without limits equals the server's trades except where older rules ran.
- **5% stop + 10% target: worse in 18 of 19 strategies** (also with the 30 s check 10 and 20 s later: 18 and 19 of 19). Sum +11.0 → −2.9 lakh; counting each different buy once +4.2 → −2.3 lakh; worse on 9 of 10 days (16 Dec is the exception).
- **No pair beats leaving the strategies alone** in the sum (0 of 71). Tight stops are the worst: 2–3% stops lose on almost everything. A 20% stop with no target costs nothing (−4,000) and is the only harmless limit, an emergency brake, not an improvement.
- Why: 32% of the winning trades were 5% or more down before they won (70 of 219 different trades); a 5% stop sells at −5.9% on average, before charges.
- Choosing each strategy's best pair on the first 5 days gives 2.96 lakh in the last 5 against 3.14 untouched; the other way round 3.47 against 7.86. Best pair per strategy (V4 no stop/20%, S10 7%/20%, S13 no stop/30%, S14 7%/none) is within what luck gives from 71 tries.
- **Do not quote the +11 lakh**: almost all of it is replay of days before the strategies ran, the days their rules were made on. On the days they really ran on the server: no limits −95,192, 5/10 −135,490, 9 strategies better and 9 worse, mostly because of 16 Dec.

### Corrections from the third check (method review, 17 Dec 03:00)
- The overlay is mechanically sound (0 of 775 missed limits; 15 and 16 Dec equal the server log to the paisa, 70 and 51 trades). The direction holds, the SIZE does not: 97% of the gap between 5/10 and "as it is" lies on days before the strategies existed. After they were built: as it is −389 per trade, 5/10 −423: no real difference, both lose.
- **S3 is not an exception:** the replay's 5-minute candles missed the server's S3 trade of 8 Dec 10:16 (+10,594). Right: +743 as it is, +3,066 with 5/10. Build replay candles from the recorded NIFTY ticks for S3.
- **Solid: small targets (2–5%) lose in all 24 combinations. Not proven: that a tight stop alone hurts** (after the strategies were built, with live-like costs, stops alone look random).
- Paper costs are harsher than real fills; with live-like costs 5/10 over the 10 days is +98k instead of −288k, and as it is +1,442k: the gap stays.
- With 5/10 the target came before the stop in 30.6% of the limit exits; a coin flip gives about 29%, break-even needs 39.2%. The entries show no edge at that distance.
- The choice on the first 5 days is not a clean test: 10 of the 19 strategies did not exist then.

Night run 17 Dec 04:00 (night_run.sh → night_run.py, then night_overlay.py): five years, S8/S15/S17 with fixed exits and all strategies with 11 limit pairs; results in results_night.txt and results_night_overlay.txt.
