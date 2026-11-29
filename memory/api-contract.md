---
name: api-contract
description: REST v1 and WebSocket /ws/market contracts
---

# API contract

Base URL: `http://localhost:8000` (frontend: `NEXT_PUBLIC_API_URL`).

Prefix: **`/api/v1`** for REST. WebSocket: **`/ws/market`** (no v1 prefix).

## WebSocket — `/ws/market`

**Client → server**

```json
{ "action": "subscribe",   "security_ids": ["13", "35001"] }
{ "action": "unsubscribe", "security_ids": ["35001"] }
```

**Server → client types:** `tick`, `candle`, `candle_history`, `snapshot` (see backend README for payloads).

## Option chain

| Method | Path | Body highlights |
|--------|------|-----------------|
| POST | `/api/v1/option-chain/expiry` | `underlying_scrip`, `underlying_seg` (e.g. `IDX_I`) |
| POST | `/api/v1/option-chain` | `underlying_scrip`, `expiry`, `n_strikes` |

## Subscriptions (Dhan feed)

| Method | Path |
|--------|------|
| POST | `/api/v1/subscriptions` — `{ security_ids, mode }` |
| GET | `/api/v1/subscriptions` |
| DELETE | `/api/v1/subscriptions` — body `security_ids` |

## Market data

| Method | Path |
|--------|------|
| GET | `/api/v1/market/snapshot/{security_id}` |
| GET | `/api/v1/market/candles/{security_id}/{timeframe}?limit=` |

## Instruments

| Method | Path |
|--------|------|
| GET | `/api/v1/instruments/search?q=&limit=` |
| GET | `/api/v1/instruments/{security_id}` |
| GET | `/api/v1/instruments/fno/options?underlying=&expiry=` |

## Auto-subscribe

| Method | Path |
|--------|------|
| GET | `/api/v1/auto-subscribe/status` |
| POST | `/api/v1/auto-subscribe/run` |

## OI analysis

| Method | Path |
|--------|------|
| GET | `/api/v1/oi-analysis/history?expiry=` |

## Strategies

| Method | Path |
|--------|------|
| GET | `/api/v1/strategies` |
| GET | `/api/v1/strategies/{id}` |
| GET | `/api/v1/strategies/S6_IC_STRANGLE/payoff?trade_id=` |

Frontend mirror: `src/lib/api.ts`.

OpenAPI: `http://localhost:8000/docs` when backend is running.