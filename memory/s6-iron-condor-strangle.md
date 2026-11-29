---
name: s6-iron-condor-strangle
description: Strategy 6 adaptive short IC / strangle package
---

# S6 — Adaptive Short Iron Condor / Strangle

**ID:** `S6_IC_STRANGLE`  
**Package:** `app/modules/strategies/s6_ic_strangle/`

## Behavior (summary)

- **Low VIX + decaying straddle** → short **iron condor** (4 legs, defined risk).
- **Moderate VIX** → short **strangle** (2 shorts, wider strikes).
- **High VIX / trend day** → no trade.
- Exits: VIX spike, delta breach, ~50% profit target (see `position_monitor.py`).

## Module files

| File | Role |
|------|------|
| `regime_classifier.py` | iron_condor vs strangle vs no_trade |
| `vix_engine.py` | India VIX (security_id 21, resolved from instrument master) via `/marketfeed/quote`. Parses `data → IDX_I → "21"` → `last_price`, `ohlc.close` = prev close (sets `vix_change_pct`). Before 2026-11-29 the parse was broken, so S6 always skipped with `vix_unavailable`. |
| `signal_engine.py` | entry gates (daily limits, regime) |
| `strike_selector.py` | Strike selection |
| `credit_calculator.py` | Short/long mid with slippage (`SLIPPAGE_PCT_S6_*`) |
| `trade_executor.py` | Build paper trade record |
| `position_monitor.py` | Exit logic |

Wired from `engine.py` (S6 branch) and `service.py` (detail + payoff).

## Fix notes (2026-11-29)

- P&L = `(credit − buyback) × trade.quantity` (was × `lot_size`).
- Lot size comes from the instrument master (65); the config fallback is now 65 (was 75).
- Entry is rejected with `wing_data_unavailable` if an iron-condor wing LTP is ≤ 0.
- Exit reason is `individual_leg_sl_pe` (typo fixed).
- `PaperTrade` carries live per-leg marks `short_ce/short_pe/long_ce/long_pe_current_ltp`, set in `apply_s6_mark`.
- Frontend: S6 detail hides the S1/S2-only panels (open positions, pending, wall OI flow). The legs table shows live marks × quantity. The straddle chart shows the entry line only, no accumulating lines.

## Thresholds in the UI (2026-11-30)

`StrategyDetail.s6_rules` (built from config) drives `VIXGauge`, `S6ExitMonitor` and `IronCondorPayoff`. The payoff scales its loss side by `max_loss_pts` (IC) or `debit_stop_loss_pts` (strangle). The hard exit uses `S6_PARAMS.hard_exit_minute`. The signal engine takes `closed_trades=` (the engine's per-tick cache).

## API

- `GET /api/v1/strategies/S6_IC_STRANGLE/payoff?trade_id=` — payoff diagram data (router validates strategy id).

## Frontend

Strategy detail route `/strategies/S6_IC_STRANGLE` — gauges, legs, payoff, exit monitor components.

## Signal types

`S6_IRON_CONDOR`, `S6_STRANGLE`, `S6_NO_TRADE` (from trade_executor / engine).