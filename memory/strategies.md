---
name: strategies
description: Paper strategy registry S1–S6 and engine
---

# Strategies (paper trading)

**Source of truth:** `app/modules/strategies/config.py` (`STRATEGY_REGISTRY`) + `engine.py` + `service.py`.

> **Paper only** — no Dhan order API in strategy module.

## Registry IDs

| ID | Name | Kind |
|----|------|------|
| `S1_FADE` | OI Wall Fade | Mean reversion |
| `S2_BREAKOUT` | OI Wall Breakout | Momentum |
| `S3_PCR_SCALP` | PCR Shift Scalp | Momentum |
| `S4_OI_BUILDUP` | OI Buildup Alert Scalp | Momentum |
| `S6_IC_STRANGLE` | Adaptive Short Iron Condor | Option selling |

## Shared parameters (`StrategyParams`)

Lot size, daily loss cap, max trades/day, IST time window, slippage, T1/T2 profit multiples, stop % — per-strategy overrides in `config.py`.

**Daily trade-count caps are OFF while paper-testing (user decision 2026-12-02).** Setting `ENFORCE_MAX_TRADES_PER_DAY` (default `true`) is set to `false` in the local backend `.env`. `cfg.ENFORCE_MAX_TRADES_PER_DAY` gates the `max_trades_per_day` check in `engine._can_enter` (S1–S4) and in the S6 signal engine. The caps (S1 3, S2 2, S3 4, S4 5, S6 2) stay in config. Still enforced: `max_open` = 1 per strategy, per-strategy daily loss limits (S1/S2 ₹4,000, S3 ₹3,000, S4 ₹2,500, S6 ₹5,000), combined ₹18,500. **Set it back to `true` before production.**

## Runtime

- Started in `main.py` lifespan: `strategy_service.start()`.
- Engine evaluates on live snapshots/candles from market + option chain path.
- State/history: `modules/strategies/store.py` + models in `models.py`.
- Redis keys:
  - `strat:open` — open trades.
  - `strat:pending` — pending signals.
  - `strat:peak:{date}` — peak OI per strike.
  - `strat:trades` — closed trades, capped.
  - `strat:signals:{date}:{strategy}` — **per strategy** since 2026-11-29, so S6's per-tick logging can't crowd out the others.
  - `strat:history:{date}` — engine snapshots, capped at `HISTORY_MAX` = 90, reloaded in `ensure_loaded`, so OI series survive restarts.
  - `strat:pcr|vix|straddle:{date}`.
- Lot size at entry comes from the instrument master for the traded contract (`lot_size_for_security_id`). `StrategyParams.lot_size` (65) is only the fallback. NIFTY = 65.
- Strike step is inferred from the snapshot (`indicators.strike_step`, fallback 50). No hardcoded 50 in S4/S6.
- Closed trades are loaded once per tick (`engine._closed_cache`) for entry guards.
- Trades whose `entry_time` date ≠ today close on the next tick with `session_carryover_exit` at their **last mark**, because today's snapshot may be a different expiry.
- REST: `modules/strategies/router.py` — list, detail, S6 payoff.

## Tests

`tests/test_s6_*.py` — regime, credit, strikes, integration.
`tests/test_option_chain_cache.py`, `tests/test_bugfix_regressions.py` — regression tests for the 2026-11 fixes (cache slicing, history round-trip, per-strategy signals, S6 qty P&L, VIX parse, carryover exit, strike step). `tests/test_strategies_s1_s4.py` — characterisation tests for S1–S4 entries, guards and exit ladders (added 2026-11-30). If a strategy change is intended, update these expectations deliberately.

## UI thresholds

`StrategyService._rules` mirrors the engine's exit ladders from config into `StrategyDetail.rules`. If you change an exit ladder in `engine.py`, update `_rules` and `tests/test_strategy_rules.py` too.

## Frontend

`/strategies` list from `GET /api/v1/strategies`; detail page uses strategy id in URL.

Deep dive for S6: `s6-iron-condor-strangle.md`.