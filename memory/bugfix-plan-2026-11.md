---
name: bugfix-plan-2026-11
description: Approved bug-fix plan (Nov 2026) for backend + frontend — scope, fix approach, status per item
metadata:
  type: plan
  status: done
  completed: 2026-11-29
  approved: 2026-11-29
  repos: [DhanAlgoBackendV2, DhanAlgoV2]
---

# Bug-fix plan — Nov 2026

Origin: full codebase analysis on 2026-11-29. The user approved fixing every listed issue. This file is the source of truth for open defects until each one is marked done.

**Ground rule:** bug fixes only. The trading idea, thresholds and entry/exit ladders of S1–S4 and S6 stay the same. No new strategies or features in this plan.

Status legend: `todo` · `done` · `deferred`

## Backend (`DhanAlgoBackendV2`)

| ID | Problem | Fix | Status |
|----|---------|-----|--------|
| B1 | Option-chain Redis cache key `oc:lots:{scrip}:{seg}:{expiry}` ignores `n_strikes`. Engine (12), OI analysis (15), auto-subscribe (5) and UI (10/12) get whichever slice was cached first. | Cache one widest window (ATM ± `MAX_N_STRIKES`=20, the request model's max) and slice per caller. | done |
| B2 | OI enrichment (`record_oi`) runs on every read, cache hits included, so `oi_tick_change` changes on every read. | Enrich once per real Dhan fetch, before caching. Cache hits return the stored values. | done |
| B3 | Strategy snapshot history is an in-memory deque, lost on restart (S1/S2 need 5 snapshots, S4 needs 4). History is also not cleared on day rollover. | Persist each snapshot to Redis `strat:history:{date}` (capped at `HISTORY_MAX`) and reload it in `ensure_loaded`. Clear history on a new day. | done |
| B4 | All strategies share one signal list `strat:signals:{date}`. S6 logs every 30s tick, so `get_signals(500)` crowds out S1–S4 signals. | Use a per-strategy list `strat:signals:{date}:{strategy}`. Overview and detail read per strategy. | done |
| B5a | S6 P&L multiplies by `lot_size`, not `quantity` (wrong if lots > 1). | Use `trade.quantity`. | done |
| B5b | S6 lot size is 75 in config. NIFTY is 65 (instrument master and `fno_lots`). | Resolve the lot size from the instrument master for the traded contract, falling back to config. Config fallback for S6 set to 65. Applies to all strategies' entries. | done |
| B5c | Exit reason typo `individual_pe_sl_pe` (the frontend expects `individual_leg_sl_pe`). | Rename. | done |
| B5d | A missing iron-condor wing LTP counts as 0, which inflates credit. | Reject the signal with `wing_data_unavailable` when a wing LTP is ≤ 0. | done |
| B5e | `vix_engine._parse_vix_quote` iterates the top-level response (`status`, `data`) instead of `data → IDX_I → sid`, so VIX is never parsed and S6 always skips with `vix_unavailable`. `set_vix_prev_close` is never called, so `vix_change_pct` is always null. | Parse `data[segment][sid]`, read `last_price` and `ohlc.close` (previous close), and set prev close. | done |
| B6a | `_can_enter` loads 500 closed trades from Redis several times per tick. | Load closed trades once per tick and update the cache on close. | done |
| B6b | Open trades carried past their session (e.g. restart the next day) are not closed until that day's hard-exit minute. | If `entry_time` date ≠ today, close immediately with `session_carryover_exit` (S1–S4 and S6). | done |
| B6c | 50-pt strike step hardcoded (S4 entry, S6 ATM straddle). | Infer the step from snapshot strikes (fallback 50). | done |

## Frontend (`DhanAlgoV2`)

| ID | Problem | Fix | Status |
|----|---------|-----|--------|
| F1 | WS `onopen` re-subscribes only `"13"`. Persisted subscriptions and auto-watch legs are lost on reload or reconnect. The backend sends `candle_history` only for `IDX_I`, so watchlist charts stay empty. | The provider tracks every subscribed id and resends the full set (defaults + persisted store) on every open. The backend sends `candle_history` for any instrument that has cached candles. | done |
| F2 | `StrikeDetailPanel` parses `{candles: [...]}`, but the backend returns `Candle[]`. | Parse the array. | done |
| F3 | S6 UI: leg table `current={null}`, P&L hardcoded ×75, Chg column green when null. Straddle chart price lines pile up on every refetch, and the "50% target" line is in different units. Generic S1/S2 tables (T1/T2, pending "awaiting candle", Wall OI flow) mislabel S6 data. `sideForSignal` mis-maps S3/S6. Duplicate "S6 P&L today" card. `trend.replace` replaces only the first `_`. Exit-monitor profit bar fills the wrong way. | Backend adds per-leg current LTPs to `PaperTrade`. Legs table uses them with `lot_size × lots`. Price lines are removed before redraw and the off-axis target line is dropped. S6 hides the S1/S2-only panels. Side is mapped from the trade's/signal's own fields. Duplicate card removed. `replaceAll`. Profit bar = progress toward target. | done |
| F4 | `WebSocketProvider` uses whole-store Zustand hooks, so the provider and every context consumer re-render on every tick. | Use `getState()` for actions and memoise the context value. | done |
| F5 | Subscribe mode mismatch: REST "full" vs WS/auto-subscribe "quote". | Frontend REST subscribe uses "quote" to match the backend. | done |

## What actually landed (2026-11-29)

Committed on `main` (2026-11-30): backend `086e8bf`, frontend `d79f2f6`.

**Backend files**
- `option_chain/service.py`: B1, B2.
- `strategies/store.py`: B3, B4.
- `strategies/engine.py`: B3, B5b, B6a–c.
- `strategies/service.py`: B4.
- `strategies/indicators.py`: `strike_step`, `round_to_step`.
- `strategies/config.py`: lot fallback 65.
- `strategies/models.py`: per-leg marks.
- `s6_ic_strangle/{vix_engine,position_monitor,signal_engine,trade_executor,regime_classifier}.py`.
- `market_data/{service,router}.py`: `get_cached_candles`; WS `candle_history` for options.
- New tests `tests/test_option_chain_cache.py` and `tests/test_bugfix_regressions.py`. **38 tests passing.**

**Frontend files**
- `hooks/useMarketWebSocket.tsx`: F1, F4, also fixes the backlog reconnect-after-unmount item.
- `types/market.ts`: `WSErrorMessage`, `WSSubscriptionRequest`.
- `hooks/useSubscriptions.ts`, `lib/api.ts`: F5.
- `components/auto-watch/StrikeDetailPanel.tsx`: F2.
- `types/strategies.ts`, `components/strategies/{S6PositionLegs,S6ExitMonitor,StraddleDecayChart,RegimeIndicator}.tsx`, `app/strategies/[id]/page.tsx`: F3.
- `tsc --noEmit` and `next build` pass. ESLint is not configured in the repo (`next lint` prompts for setup).

**Behaviour notes**
- S6 could not trade before this fix, because VIX was never parsed. Expect the first real S6 signals and trades after deploy.
- Signals logged earlier today under the old shared key `strat:signals:{date}` are not shown. New signals use per-strategy keys.

## Follow-up batch (approved 2026-11-30)

| ID | Item | Fix | Status |
|----|------|-----|--------|
| X1 | `data/instruments.csv` was stale: its newest weekly NIFTY expiry was 2026-06-09, so current contracts were missing and lot sizes fell back to config. | Re-downloaded the CSV. Added `app/modules/instruments/downloader.py`: at startup, `refresh_if_stale` re-downloads `instruments.csv` if its mtime is before today (IST). The download is atomic (`.part` file + rename), and on a network error the existing file is kept. Toggle with `INSTRUMENTS_AUTO_REFRESH` (default on). The script now reuses the module. | done |
| X2 | S1–S4 had no tests. | `tests/test_strategies_s1_s4.py` (34 tests) pins current behaviour: guards (window, lunch, expiry afternoon, max open, trades/day, loss caps), S1/S2/S3/S4 entries (strike choice, slippage, T1/T2/SL, spot SL), S2 pending + expiry, S4 two-phase + flag TTL, S1/S2 exit ladder, S3/S4 scalp ladders. Also `tests/test_instrument_downloader.py` (5). **76 tests passing.** No strategy logic changed. | done |

| X3 | Frontend cleanup. | Removed unused deps (axios, 7× Radix, date-fns, cva). ESLint flat config (`eslint.config.mjs`, next core-web-vitals + typescript), `npm run lint` = `eslint .` (clean). `ExpirySelector` stale cleanup also sends a WS unsubscribe, so the provider no longer re-subscribes expired contracts on reconnect. `OptionChainTable` rows are `memo` and select only their own two ticks and subscription flags, not the whole ticks map. Auto-subscribe: `useAutoSubscribePolling` is mounted once in providers, and `useAutoSubscribe` is a read-only `useShallow` selector (was polled twice on /auto-watch). Sidebar highlights nested routes. Removed dead code: optionChainStore chain/loading/error, marketStore `getLatestTick`/`getCandles`/`is_closed` param, subscriptionStore `getSecurityIds`/`clear`, utils `formatSignedNumber`/`formatLargeNumber`/`formatPct`/`epochToIST`. | done |
| X4 | S6 hardcoded thresholds and backend leftovers. | Backend `StrategyDetail.s6_rules` (`S6Rules`: vix_low/high, vix_spike_pts, leg SL multiple, delta breach, debit multiplier, profit pct, hard_exit) is built from config. The payoff response adds `max_loss_pts` (IC) and `debit_stop_loss_pts`. `VIXGauge`, `S6ExitMonitor` and `IronCondorPayoff` read these instead of 14/18, 2.5, 3×, 0.40, 14:30, 100-pt wing. Payoff empty and closed-trade captions fixed. `hard_exit_s6` and its message use `S6_PARAMS.hard_exit_minute` (same 14:30). The S6 signal engine loads closed trades once (or takes the engine cache via `closed_trades=`). Removed engine dead code `_today_realized`/`closed_today_count`. Fixed 11 ruff F401s. New `tests/test_s6_thresholds.py`. **81 tests passing.** | done |
| X5 | S3/S4 explainer text hardcoded thresholds. | `StrategyDetail.rules` (`StrategyRules`, S1–S4) carries the T1 exit %, stop %/₹, hold cap, hard exit, pending expiry and S4 RBT thresholds, built by `StrategyService._rules` from config. The page builds its explainer text from it (`exitLadderText`). The exit label "Profit target (50%)" is now "Profit target". `tests/test_s6_thresholds.py` was renamed to `tests/test_strategy_rules.py`. **82 tests passing.** | done |
| X6 | CE/PE colours split across screens. | **User decision (2026-11-30): CE red / PE green app-wide** (CE = resistance, PE = support). Swapped the option chain table (headers, LTP, checkboxes), OI distribution legend + `OIChart`, auto-watch sidebar and detail, watchlist and subscribed-card badges. P&L / price-change colours (green up, red down) and sign-coloured Chg-OI bars are unchanged. | done |

## Live-session fixes (from the 30 Nov session, approved 2026-12-01)

See `session-2026-11-30.md` for the evidence.

| # | Problem | Fix | Status |
|---|---|---|---|
| D1 | Post-close NIFTY print (26,150.55) got into the 15:29 candle and 2 engine snapshots at 15:30. | `nse_session`: the close is now exclusive. `is_nse_session_bucket` and `is_nse_trading_hours_now` end at 15:29:59, so no 15:30+ tick reaches candles and the engine, OI analysis and index poll stop at 15:30:00. | done |
| D2 | False 10:27 low (25,607.2 = previous close). `_inject_index_quote_tick` took yesterday's stored NIFTY tick from Redis, stamped it with "now" and pushed it into today's candle. | New `MarketDataService._fresh_index_snapshot`: the stored tick is used only if it's from today and its price moved within 60s (`_INDEX_FROZEN_SEC`). Otherwise it fetches a REST quote. This also covers a frozen price after sleep or a feed drop. | done |
| D3 | After a gap, the indicators compared across it (S4's false 12:55 flag). | Engine `_reset_if_gap`: if the new snapshot is more than `cfg.GAP_RESET_SEC` (120s) after the last one, it clears OI history, pending S1/S2 signals and S4 phase-1 flags. It keeps peak OI and open trades and logs a warning. This covers sleep, network loss and late restarts (Redis-restored history counts as well). The strategies simply re-warm, as after a fresh start. | done |
| D4 | `strat:history` keeps only 90 snapshots, so a day can't be replayed. | Every engine snapshot is also appended to `data/recordings/snapshots-YYYY-MM-DD.jsonl` (setting `SNAPSHOT_RECORDING_DIR`; empty disables it; gitignored). About 750 lines per day, a few MB. | done |

New `tests/test_data_gaps.py` (12 tests). **94 tests passing.** No strategy entry or exit rule changed.

| # | Problem | Fix | Status |
|---|---|---|---|
| D5 | On connect Dhan's WS can send a days-old NIFTY value (1 Dec 01:41: 25,607.20 stamped 27 Nov). `effective_tick_epoch` re-stamped it to "now", so it could enter today's candle and the stored `tick:13`. | `nse_session.is_stale_index_tick`: an IDX_I tick whose LTT is more than 8h behind chart-now (`STALE_INDEX_TICK_SEC`) is dropped at the top of `TickAggregator.process_tick`, logged as `Dropped stale index tick`. Live index LTTs are at most 5.5h behind (real-UTC vs chart epoch). | done 2026-12-02 |
| T1 | No end-of-day summary. | `app/modules/strategies/report.py` (pure Markdown helpers) + `scripts/daily_report.py` → `data/reports/report-YYYY-MM-DD.md` (coverage/gaps, NIFTY OHLC, VIX, P&L per strategy, trades, signal states and top reasons). `backend.sh auto-stop` runs it after the 15:35 stop and shows a notification; `backend.sh report [DATE]` by hand. | done 2026-12-02 |
| T2 | No way to test a strategy change before going live. | `app/modules/strategies/replay.py` + `scripts/replay.py DATE [--strategies] [--limits on/off] [--lots N] [--set NAME=VALUE] [--out file]`. Feeds the recording through `StrategyEngine.process_snapshot` (the live tick was split into build + process) with an in-memory store, so Redis is never touched. VIX comes from the recording (the engine now writes `vix` into each recorded snapshot), else Dhan 1m. NIFTY 5m candles come from Dhan (cached in `data/replay_cache/`), else are built from recorded spot. **Verified:** replaying 1 Dec with live settings reproduces the 3 live S1 trades exactly. | done 2026-12-02 |

| D6 | Candles missed during a feed drop or sleep stayed missing (the startup bootstrap only refetches below 75% coverage). | `MarketDataService._gap_backfill_loop`: every 60s during market hours, `backfill_session_gaps` finds closed buckets from 09:15 to now−2min with no stored candle (`_missing_session_buckets`), fetches today's intraday from Dhan REST and adds **only** those buckets via the new `MarketDataStore.merge_closed_candles`. That method rewrites the series sorted newest-first (unlike `save_candle`, which puts a row at the head) and never overwrites existing bars. It is index candles only (the `get_default_index_keys` set, all `candle_timeframes`), at most 3 REST attempts per bucket, logged as `Gap backfill: … filled N`. No REST call when nothing is missing; a day with no candles is left to the startup bootstrap. The frontend chart shows refilled bars after a reload (they aren't broadcast, since out-of-order updates would break the live chart). Not refillable: option-chain snapshots and strategy OI history (the engine re-warms via D3). | done 2026-12-02 |

`tests/test_replay_report.py` (+8). **105 tests passing.** D6: `tests/test_gap_backfill.py` (+7), **112 passing**; merge verified on real Redis with a throwaway key. Dhan quirk: overnight (about 03:30 IST), `/charts/intraday` returned empty for the previous day (1 Dec) while older days worked. The replay falls back to the recording.

## Out of scope / backlog (not approved yet)

- **Gap backfill:** refill missed candles plus per-contract OI from Dhan `/charts/intraday` (`oi: true`) on reconnect. First verify the timestamp alignment, since option bars came back stamped to 15:39. The bootstrap check only refetches when fewer than 75% of the bars are present, so a 25-minute hole isn't refilled.
- **Strategy-design questions (user decision):** an S1 re-entry cooldown or OIM entry threshold (S1's quota was used by 10:38 on 30 Nov); an S6 credit floor scaled by days to expiry or IV (183 `credit_too_low` rejections the day before expiry).


## Verification

- Backend: `pytest` (existing 26 tests plus new regression tests for B1, B5a, B5e, B6c).
- Frontend: `npm run type-check`, `npm run lint` (ESLint, clean) and `npm run build`.
