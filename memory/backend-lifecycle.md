---
name: backend-lifecycle
description: FastAPI startup and shutdown sequence in main.py
---

# Backend lifecycle

Entry: `app/main.py` — `create_app()` → module-level `app` for uvicorn.

## Startup order (`lifespan`)

1. `redis_client.connect()`
2. `dhan_client.connect()`
3. `market_data_service.wire()` — registers aggregator callbacks
4. `feed_manager.add_callback(tick_aggregator.process_tick)`
5. `refresh_if_stale` (thread; if `instruments_auto_refresh`), then `instrument_service.load_instruments()` — reads `data/instruments.csv`
6. `market_data_service.bootstrap_default_indices()` — intraday history
7. `feed_manager.start()` — background Dhan WS loop
8. `feed_manager.subscribe(default_keys)` — NIFTY index keys from instruments
9. `auto_subscribe_service.start()`
10. `oi_analysis_service.start()`
11. `strategy_service.start()` — S1–S4 + S6 paper engine

## Shutdown (reverse)

Stop strategy → OI analysis → auto-subscribe → market_data → feed_manager → dhan_client → redis.

## Routes mounted on app

- `api_v1_router` — prefix `/api/v1`
- `ws_router` from `market_data.router` — WebSocket at `/ws/market` (see `api-contract.md`)

## Health

- `GET /health` → `{"status": "ok"}`

Editing startup: keep order dependencies in mind (Redis + Dhan before feed; instruments before subscribe).