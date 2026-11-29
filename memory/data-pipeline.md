---
name: data-pipeline
description: Live tick ingestion through candles to frontend WebSocket
---

# Data pipeline

## Flow

```
Dhan WS (binary) → DhanFeedManager (core/market_feed.py)
                → TickAggregator (modules/market_data/aggregator.py)
                → MarketDataService (modules/market_data/service.py)
                    ├── in-memory / Redis store (modules/market_data/store.py)
                    └── WebSocketManager → frontend clients (/ws/market)
```

## Binary tick packet (summary)

Little-endian. First byte response code: 2=Ticker, 4=Quote, 8=Full. Security ID at offset 4 (uint32), LTP float32 @ 8. Full table in backend `README.md`.

## Candles

- Timeframes from `settings.candle_timeframes` (default `1m`, `5m`, `15m`).
- WS emits `candle` (partial/closed) and `candle_history` on connect.

## Frontend consumption

- `hooks/useMarketWebSocket.tsx`:
  - Connects and reconnects, and re-sends every tracked id plus persisted subscriptions on open.
  - Dispatches messages via `useMarketStore.getState()`, so the provider does not re-render per tick.
  - The context value is memoised.
  - Superseded sockets (StrictMode, unmount) do not reconnect.
- `store/marketStore.ts` — ticks, candles, snapshots per security ID.

## Option chain (separate path)

REST via `modules/option_chain` — Dhan API with Redis cache (`option_chain_cache_ttl`, default 3s rate-limit alignment).

## Strategies

`strategy_service` / `engine.py` consumes live option chain snapshots and index candles — not a separate feed.