---
name: gift-direction-2026-12-27
description: Taking a strategy's signals only in the direction of GIFT Nifty's overnight move (2025 + 2026, 17 strategies, real engine) - no strategy passes; GIFT Nifty's direction does not tell where NIFTY goes after the open
metadata:
  type: strategy
  status: checked 27 Dec 2026, nothing built
---

# Signals only in GIFT Nifty's direction (27 Dec 2026)

The user's idea: read GIFT Nifty and the news before the open, decide the day's direction, take a signal only when it
points the same way (up day: call buys only; down day: put buys only). Asked for a backtest on 2026 with the strategies
we have. Code and results: `research/gift_direction_2026-12-27/` (gift_download.py, run.py, report.py, check.py,
results.txt, results_check.txt; results_before_rollfix.txt = first run, before the roll-over correction below).
Plan and pass mark were committed before any result (d072c8e).

## Data
- **Dhan has GIFT Nifty's 1-minute history**: security 5024, IDX_I, `/v2/charts/intraday`, about 21 hours a day.
  Downloaded 2024-2026 to `data/index/giftnifty-1m-YEAR.csv.gz` (server and Mac `data/server/index/`), ts = chart clock.
- **Caveat: the series changes to the next month's contract after each monthly expiry** (a jump of +0.35% to +0.7%, at
  16:00-16:35 or at midnight). Found after the first run. 19 such mornings in 2025-2026 are detected by GIFT Nifty's
  premium over NIFTY (same minute, 15:25 the day before against 09:20) rising 0.3% or more; on those mornings NIFTY's
  own opening gap is used. Premium noise on normal days is about 0.15%. From late Nov 2026 the series also has odd
  05:15 candles. Any later use of this series must handle the roll-over.
- News: no record of past news can be scored without hindsight; overnight news is what moves GIFT Nifty, so its move
  stands for both.
- Engine: `research/history/hist.py` as built (10 lots, day stop ₹1,000 a lot, charges), each of 489 days (1 Jan 2025 -
  24 Dec 2026) run three ways: as built, call buys only, put buys only (gate on `_enter_trade`; a refused signal is
  simply not taken). As-built totals equal the 16 Dec retest on 482 of 482 days. 17 strategies trade (S1 fades, S4, S7-S17).

## Directions tested
G1 (main) GIFT Nifty 09:10 against 15:30 of the previous trading day · G2 the same, only moves of 0.25% or more ·
G3 NIFTY's opening gap · G4 G1 confirmed by NIFTY at 09:30 (no trade before 09:30).

## Results
1. **The direction itself says almost nothing about the rest of the day.** After a GIFT "up" or "down" morning NIFTY
   went on the same way from its open to the close on 53% of days (2025 53%, 2026 53%), average +0.010% a day, t 0.3.
   G2 57% (t 0.7), G3 51%, G4 54%. The overnight move is already in the opening price.
2. **No strategy passes, under any of the four rules** (pass = profit in both years, t 2, beats 95% of random
   directions in each year). With G1 every strategy loses in both years except S16 in 2025 (+89k, luck 5%), which
   loses in 2026 (−193k).
3. All 17 together, per trade: 2025 as built −1,391, with G1 −1,378, against G1 −1,391. 2026 as built −862, with G1
   −1,154, against G1 −495. So in 2026 trading WITH GIFT Nifty was worse than trading against it; in 2025 no difference.
   "With" beat "against" in 10 of 34 strategy-years (a coin toss gives 17).
4. S8 (live): 2025 as built −1,244 a trade, with −982, against −1,527; 2026 as built −1,280, with −1,111, against −463.
5. The totals shrink (2025 −10.0M → −6.9M) only because fewer trades are taken, not because each trade is better.
6. 2026: put buys lost far less than call buys on every kind of day (up mornings: puts +61 a trade, calls −1,751;
   down mornings: puts −630, calls −1,007); 2025 shows the same lean but small. Not a GIFT effect; one year only.
7. December 2026 (3-24 Dec, 16 days, the days the rules were tuned on): too few trades to read.

## Conclusion told to the user
GIFT Nifty's morning direction is not a filter that turns these strategies around. Nothing built, nothing changed in
the app. Not tried: a hand-made news score (cannot be backtested fairly), GIFT Nifty during the day.
