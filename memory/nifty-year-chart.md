# NIFTY chart with the whole year (built 19 Dec 2026, user-specified)

User's words: "nifty chart should contain full 2026 chart, so we can have better analysis ... we already have 2026 NIFTY data, add it, and live data we will record ... everywhere NIFTY chart is ... option chain not required, only NIFTY."

## What it is
One NIFTY chart component on the Dashboard, the Live page and the Replay: candles of 1 min, 5 min, 15 min, 1 hour (from 09:15) or 1 day, from 1 January to now. Past days come from a store on the backend; today's candles come from the price stream. In the replay the history stops the day before the replayed date.

## Data
- Store: `{NIFTY_HISTORY_DIR}/nifty-1m-YEAR.csv.gz` (default `data/nifty`), 1-minute rows on the chart clock, with the source of each day.
- Sources, best wins: `dhan` (Dhan's 1-minute index candles, exact) > `ticks` (recorded feed ticks, exact) > `spot` (the per-minute `spot` column of the option history in `data/history/nifty_1m`).
- Measured: `spot` is NIFTY at the END of each minute (within about 0.5 point of the tick close). Candles made from it have exact closes; highs and lows are about 3 to 5 points short.
- 2026 built on the Mac: 238 days, 89,240 candles (228 days spot, 10 days ticks: 7-18 Dec).
- At every backend start a background thread adds this year's missing days from the option history and the recorded days up to yesterday (`NiftyHistory.catch_up`).
- `python -m scripts.nifty_history status|build|download [YEAR]`; `download` fetches exact candles from Dhan (a few requests, needs a valid token, refused in market hours). NOT run yet: the token had expired.

## Code
- Backend: `app/modules/market_data/nifty_history.py`, `GET /api/v1/market/nifty-history?tf=&start=&before=&limit=`, settings `nifty_history_dir`, `option_history_dir`; tests `tests/test_nifty_history.py`.
- Frontend: `src/components/live/NiftyChart.tsx` (own chart, not the candle store: 18,000 five-minute candles would be re-sorted on every tick there), used in `app/page.tsx`, `app/live/page.tsx`, `app/replay/page.tsx`. 1-minute candles load ten days at a time as the user scrolls back.

## State
Built and tested on the Mac (1,095 tests; seen in the replay at 1 min and 1 day). Not committed, not deployed on 19 Dec 03:30.
