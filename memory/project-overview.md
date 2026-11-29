---
name: project-overview
description: NAlgo platform purpose and architecture summary
---

# Project overview — NAlgo

**NAlgo** is a personal live trading platform: real-time Dhan market data, option chain UI, OI analytics, and **paper** option strategies (including Strategy 6 short iron condor / strangle).

## Components

```
┌─────────────────────┐     REST / WS      ┌──────────────────────┐
│  DhanAlgoV2         │ ◄────────────────► │  DhanAlgoBackendV2   │
│  Next.js frontend   │   localhost:3000   │  FastAPI backend     │
└─────────────────────┘                    └──────────┬───────────┘
                                                      │
                    ┌─────────────────────────────────┼─────────────────┐
                    ▼                                 ▼                 ▼
              Dhan WebSocket                    Dhan REST API         Redis
              (binary ticks)                    (option chain, etc.)   (cache)
```

## Repo naming

- **Product name in UI/docs:** NAlgo (`nalgo-backend`, `nalgo-frontend`).
- **GitHub V2 repos:** `DhanAlgoV2`, `DhanAlgoBackendV2` (created 2026-11-23; same history as June 2026 originals).
- **Legacy mirrors:** `DhanAlgo`, `DhanAlgoBackend` — treat as duplicates; prefer V2 paths for new work.

## Feature areas (user-facing)

| Area | Frontend route | Backend module(s) |
|------|----------------|---------------------|
| Dashboard | `/` | market_data, subscriptions |
| Option chain | `/option-chain` | option_chain, instruments |
| Watchlist | `/watchlist` | subscriptions, market_data WS |
| Auto watch | `/auto-watch` | auto_subscribe |
| OI analysis | `/option-chain-analysis` | oi_analysis |
| Strategies | `/strategies`, `/strategies/[id]` | strategies (+ s6_ic_strangle) |

## Non-goals (current codebase)

- No built-in broker order placement in strategy engine.
- No multi-user auth — single-user local/dev deployment assumed.