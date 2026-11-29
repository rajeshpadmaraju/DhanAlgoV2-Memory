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

## Out of scope / backlog (not approved yet)

- Frontend: unused deps (axios, Radix, date-fns, cva). `ExpirySelector` stale cleanup sends no WS unsubscribe. `OptionChainTable` subscribes to the whole ticks map. Auto-subscribe status polled twice. CE/PE colour inconsistency. Sidebar active match is exact. Dead store members and helpers.
- Tests for S1–S4 signal and exit logic.
- ESLint config for the frontend (`next lint` is unconfigured and deprecated).
- Pre-existing unused imports flagged by `ruff --select F` (11).
- Leftover dead code in the engine (`_today_realized`, `closed_today_count`). S6 `signal_engine` still re-reads closed trades 3× per check.
- Payoff empty-state text says "Open a trade" while showing a closed trade. `IronCondorPayoff` and `S6ExitMonitor` still hardcode the 100-pt wing, 2.5 VIX, 3× and 0.40 thresholds.

## Verification

- Backend: `pytest` (existing 26 tests plus new regression tests for B1, B5a, B5e, B6c).
- Frontend: `npm run type-check` and `npm run lint`.
