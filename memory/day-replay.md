# Day replay: the "Replay" tab (built 19 Dec 2026, user-specified)

User's words (18 Dec night): "I was busy today so didn't take action. I want to replay just like today morning live what had happened ... replays each buy alert and I will take action and see where I would have sold. NIFTY chart, option chart act same like real market ... ticks with real data ... I can place orders, it stays internal, no Dhan ... like paper trade but after market, recap ... so accurate." And: "I need to replay, not you" (the replay is the user's to play; I only test it).

## What it is
A new tab `/replay`. A recorded day plays again; each entry of one strategy arrives as a BUY signal at its second; the user buys / skips / holds / sells with the SAME panel as the Live page; a result table shows what it would have made, next to the strategy's own paper trade. Nothing can reach Dhan, Telegram or the Mac sounds.

## How it is built
- Backend `app/modules/day_replay/`: `exchange.py` (SimExchange, stands in for DhanOrderClient), `data.py` (ticks-DATE.csv.gz, snapshots-DATE.jsonl, the strategy's closed paper trades), `session.py` (replay clock driving the REAL `LiveBroker`, subclass `ReplayBroker`), `router.py` (`/api/v1/replay/...`, `/ws/replay`).
- The rules are not copied: the live broker runs on a replay clock (`now_fn`, `_mono`) with its own folder `data/replay/runs/ID/`. So signals, limit orders, 10-minute end, safety sell, day stop, 15:10 are the live code.
- Two small changes to `live/broker.py`: `self.log` (the replay's lines stay out of the server log) and `LiveBroker.SUPPORTED` (the replay allows every bought-option strategy; live is unchanged).
- Trades come from Redis (last 1,000 only), so they are copied to `data/replay/days/trades-DATE.json` whenever the days are listed.
- Frontend: `src/app/replay/page.tsx`, `hooks/useReplay.ts`, `hooks/useLiveSource.tsx` (tells `LiveTradePanel` / `BuySignalCard` whether they serve live or replay), `types/replay.ts`. Replay prices use security ids starting with "R:", so they can never mix with live prices.
- Speeds 1, 2, 5, 10, 30, 60; "Next signal" (stops 20 s before it, only when nothing of the user's is open); the clock pauses when no Replay page has been open for 5 s; refused 09:00-15:35 on trading days while live trading is on.
- Nothing of a later time is shown: a contract's chart, a signal and the strategy's own result appear when the clock reaches them.

## Facts found while building (keep)
- Snapshot `epoch` is IST written as UTC (+19,800 s), like tick `ltt`. Real time = the `ts` field.
- The engine acted about 1 s after an option chain's time stamp (signals of 18 Dec: +0.6 to +1.6 s; buy orders of 16-17 Dec: +1.1 to +1.8 s). The replay uses 1.0 s.
- A tick exit's `exit_time` is cut to the second; the causing tick comes later in that second. The replay plays the exit right after the first tick at `exit_ltp`.
- Fill model: buy at LTP + (ask - LTP) of the last recorded chain, sell at LTP - (LTP - bid); each gap 0.05 to 1%. The paper model (mid + slippage) is about 0.3 points too pessimistic per side.

## How accurate (measured 19 Dec)
- 85 real fills of 7-17 Dec against the model: buys 0.02 points better than the model, sells 0.05 better, about 0.3 either way per fill.
- Whole replay in algo mode against the real algo trades of 11-17 Dec: 17 buys, mean difference +0.03 points (abs mean 0.46); 10 sells +0.06 (abs mean 0.32); per-trade result within 0.47% of the buy price on average, worst 1.0%.
- 18 Dec, S8, 5 lots, algo mode: -2,600 (paper model: -3,744).
- Not checkable: a waiting limit order fills when a recorded tick touches its price; a real order may be behind others in the queue.

## Tests
`tests/test_day_replay.py` (24): exchange, day loader, timing, signals, fills, safety sell, day stop, jump, speeds, charts, no network, API, market-hours block. Whole suite 1,088 passed. Browser rehearsal on the Mac with the real recordings.

## Added later on 19 Dec (user asked while playing)
- Click a signal in "Signal by signal": its option's chart opens and keeps moving after the exit, with the signal, the user's buy and sale and the strategy's sale marked, and "x% since your sale".
- 10-second candles next to 1-minute ones (a buy and a sale a minute apart sat on one candle), "Zoom to trade", prices on the arrows; charts open on the trade, not on the whole day.
- User then asked for the same on the Live page ("all the important features like charts and buttons, any fixes, relevant for the Live page"):
  - shared components `OptionChart` (controls), `TradeReviewChart`, `NiftyChart` in `src/components/live/`;
  - Live page: chart button on every row of "Today: live vs paper", NIFTY chart with arrows at the day's signals, candle size choice and buy / sell-signal arrows on the signal card and the open trade;
  - backend `app/modules/market_data/fine_candles.py`: 10-second option candles in memory (a tick callback, no Redis; lost on a restart during the day; page falls back to 1-minute), `GET /api/v1/market/fine-candles/{sid}`; `buy_signal_at` / `buy_signal_price` on each position in `/live/status`.
- Checked on a fake Dhan with Friday's recorded prices (signal card, open trade, review chart) and in the replay. 1,091 tests pass.

## State
Built and tested on the Mac on 19 Dec. The user committed the replay itself (backend 2c53d62, dc2fea5; frontend 86548c9, f2255cc). The Live page chart work and the 10-second live candles are NOT committed yet. Nothing is deployed (server still on 7f43a2e). A preview of the replay runs on the Mac (ports 3001 / 8011, scratch folder); it has the replay as of 01:15, not the later Live page work.

## Several strategies in one replay (21 Dec 2026)
The user asked to pick any number of strategies for a replay; all their signals come side by side.
- Each chosen strategy gets its OWN copy of the live broker on its OWN simulated exchange (`ReplaySession.brokers` /
  `.exchanges`, keyed by strategy). So each plays exactly as if it were the live strategy: its own one-trade-at-a-time
  rule, its own day stop (₹1,000 per lot), its own signals. The live broker code was not changed (S8 trades live on it).
- One clock for all; a tick goes only to the strategies that trade that contract. The Buys / Sells switches apply to all.
  Buy / Skip / Sell go to the broker of the strategy that signalled (`broker_of(trade_id)`).
- `/replay/start?strategies=A,B,...` (max 30; `strategy=` alone still works). `/replay/status` "live" is ONE merged
  ledger (all signals, positions, alerts with `strategy`); results have `strategy_id` per row and `by_strategy` totals.
- Frontend: tick boxes per strategy of that day (All / Only S8 shortcuts), "S8 + S12 + S15 · 5 lots each", every open
  trade shown with its strategy badge, a "you against each strategy" table, a Strategy column per signal.
- Checked: 27 replay tests (3 new), 1,099 in all. On the server with a test copy (port 8001, then removed): all 15
  strategies of 18 Dec (47 signals) play the whole day in 8.1 s; S8 + S15 signalled 10:31:57 together and both were
  held at once. The test run was deleted.
- Note: switching Sells to Algo AFTER a sell signal has passed does not sell that trade (live broker rule, as before).
- State: committed (backend d87b86b, frontend d688ed7) and deployed 21 Dec 02:25 IST; server tests 1,099 passed; backend restarted.

## Buy a signal's option again, any time that day (21 Dec 2026)
The user asked: after a signal (bought or not, over or skipped) its option must stay buyable and sellable all day.
- Backend: a separate "YOU" desk in the replay (`OwnBroker` + its own SimExchange, folder runs/ID/you). `POST
  /replay/signals/{id}/again` opens a buy card for that signal's option (buy now / limit / skip, 10 minutes), only for
  signals that have come. Own trades are never "orphan"-sold (always alive), the 15:10 sell and the day stop apply;
  unlike a strategy, several own trades may be open at once. The strategies' brokers are never touched.
- Results: rows with strategy_id "YOU" (+ `of` = the signal), in "you" totals and `by_strategy["YOU"]`, never in the
  strategy totals. Alerts say "YOUR OWN BUY".
- Frontend: "Options of today's signals" under the trade panel (each option, which strategies signalled it, price now,
  Buy); card titled "YOUR OWN BUY"; YOU badge in the results.
- Checked: 29 replay tests (2 new), 1,101 in all; on a test copy (server port 8001, scratch frontend copy on 3001, both
  removed): 18 Dec, S8 signal skipped, at 10:55 bought again at 178.65, sold 178.10, -363 after charges. Test run deleted.
- State: not committed, not deployed.

## The Live page like the Replay page (21 Dec 2026, during market hours)
The user: "live trading chart and other also just like replay ... all buy and charts should be same".
- Frontend (applied to the user's frontend at ~11:40 after testing a scratch copy through a READ-ONLY relay to the live
  backend; not committed): Live page = trade panel, "Options of today's signals", then the NiftyWorkspace (NIFTY now,
  indicators, drawings; own settings/drawings `nalgo.live.*`) instead of the old NiftyChart. The options section is now
  shared (`components/live/SignalOptions.tsx`) by Live and Replay; "buy again" is a LiveControl kind ("again"), sent to
  /live or /replay by useLiveSource. Own cards: strategy "YOU" (replay) or trade id "you-..." (live).
- Backend (not committed, not deployed: market hours): LiveBroker.buy_again / POST /live/signals/{id}/again. A new card
  `you-N-<signal id>` through the SAME live broker (a second broker on the account would break reconcile), offered
  quietly (no Telegram, no Mac sound; alert "YOUR OWN BUY: waiting for you"). Ids starting "you-" are always alive in
  on_tick, so the card/position is never ended or "orphan"-sold when the strategy's paper trade ends. Live rules stay:
  one live trade at a time, day stop, max entries, safety sell, 15:10. Status has `day_signals` (all of today's).
  3 tests in tests/test_live_buy_signal.py; 1,115 pass. The options section shows only once the backend has day_signals.
- NOT done on purpose: other strategies' signals on the Live page (they are paper only; only S8 trades live).
