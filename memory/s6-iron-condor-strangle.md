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
| `vix_engine.py` | VIX inputs |
| `signal_engine.py` | entry gates (daily limits, regime) |
| `strike_selector.py` | Strike selection |
| `credit_calculator.py` | Short/long mid with slippage (`SLIPPAGE_PCT_S6_*`) |
| `trade_executor.py` | Build paper trade record |
| `position_monitor.py` | Exit logic |

Wired from `engine.py` (S6 branch) and `service.py` (detail + payoff).

## API

- `GET /api/v1/strategies/S6_IC_STRANGLE/payoff?trade_id=` — payoff diagram data (router validates strategy id).

## Frontend

Strategy detail route `/strategies/S6_IC_STRANGLE` — gauges, legs, payoff, exit monitor components.

## Signal types

`S6_IRON_CONDOR`, `S6_STRANGLE`, `S6_NO_TRADE` (from trade_executor / engine).