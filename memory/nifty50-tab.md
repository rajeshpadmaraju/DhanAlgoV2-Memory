# NIFTY 50 tab (built 20 Dec 2026)

Status: committed (backend 0d3fc7a, frontend a63b352) and **deployed 20 Dec 02:03 IST** with everything from 18-19 Dec
(Replay, fine candles, S6 V2/V3, NIFTY history); server tests 1096 passed; backend restarted, NIFTY history serves. Asked for on 20 Dec: a new tab with the full
last 12 months of NIFTY 50, easy to analyse with signals, with drawing tools. Strategies come later, as more rules.

## What it is

Frontend `/nifty50` (sidebar "NIFTY 50"):

- Candles 1m, 5m, 15m, 1H, 1D, 1W for the last 12 months (today live from the feed); zoom 1D/5D/1M/3M/6M/1Y; legend
  with OHLC, change and indicator values under the mouse; header with 12-month change, high, low, day range, ATR, gaps.
- Indicators: 4 moving averages (EMA/SMA, any length), Bollinger, Supertrend, 20-candle range, previous day H/L/C,
  CPR + R1/S1, 15-minute opening range; panes RSI, MACD, ATR, ADX. Indicators get warm-up candles from before the 12
  months, so SMA 200 has its full length from day one. Checked against an independent Python calculation: exact.
- Signals (8 rules, `src/lib/nifty50/signals.ts` RULES): EMA 9/21 cross, Supertrend flip, RSI 30/70, MACD cross,
  Bollinger re-entry, 20-candle breakout, ORB 15 min (1/5/15m only), previous-day high/low break (intraday only).
  Table per rule: count, % right, avg/median points after N candles, best/worst on the way; optional "stop at the
  day's close". NIFTY points only: no options, costs or stops. List of every signal; click = scroll + highlight.
- Drawings (`src/components/nifty50/drawings.ts`, a lightweight-charts primitive): trend line, ray, horizontal,
  vertical, rectangle, Fibonacci, measure, text; magnet, 7 colours, select/drag/handles, Delete, Esc. Kept in the
  browser's localStorage; anchored by time + price, so they stay when the candle size changes.

Backend: `NiftyHistory.catch_up` now fills last year too; `view()` counts sources over every year in the range;
GZip middleware (a year of 1m candles: ~7 MB JSON, 1.2 MB gzipped).

## Data on the server

`data/nifty/nifty-1m-2025.csv.gz` (249 days) and `-2026.csv.gz` (239 days, to 18 Dec): all Dhan's own 1-minute index
candles (exact), downloaded 20 Dec 02:11 IST after the new token (`python -m scripts.nifty_history download YEAR`).
The spot-built days they replaced were 2-6 points short at the highs/lows (12-month high 26,371.05 -> 26,373.20,
low 22,185.65 -> 22,179.90). New days are added from the recorded ticks at each start-up (exact too).

## In the Replay tab (20 Dec, frontend only, not committed yet)

- The Replay page shows the same chart (shared `src/components/nifty50/NiftyWorkspace.tsx`): 12 months before the
  replayed day, then that day from the replay stream up to its clock; the strategy's signals as blue arrows; the
  indicator rules as arrows (no analysis table there). Own settings and drawings (`nalgo.replay.*`).
- "NIFTY now" (`NiftyNow.tsx`, both pages): trend vs EMA 20/50 and SMA 200, Supertrend, RSI, MACD, ADX, vs yesterday's
  H/L, CPR and the opening range, today's move and place in the day's range, at the newest candle. The user asked
  for it to judge a signal when it comes. Replay order now: controls, your trade (the BUY card), NIFTY now, chart.
- Fixed an old Replay bug: opening the page during a replay could leave the NIFTY chart with only the minutes after
  opening (prices were cleared after the stream had sent the whole day, which it sends once a connection). Now a new
  connection is opened for each replay, after the clearing.
- Tested with one replay of 18 Dec on the server (signal 1 at 10:31:57); that test run was deleted afterwards.
