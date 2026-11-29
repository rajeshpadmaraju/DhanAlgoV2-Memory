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

## Runtime

- Started in `main.py` lifespan: `strategy_service.start()`.
- Engine evaluates on live snapshots/candles from market + option chain path.
- State/history: `modules/strategies/store.py` + models in `models.py`.
- REST: `modules/strategies/router.py` — list, detail, S6 payoff.

## Tests

`tests/test_s6_*.py` — regime, credit, strikes, integration.

## Frontend

`/strategies` list from `GET /api/v1/strategies`; detail page uses strategy id in URL.

Deep dive for S6: `s6-iron-condor-strangle.md`.