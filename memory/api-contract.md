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

**Server → client types:** `tick`, `candle`, `candle_history`, `snapshot`, `auto_subscribe_update`, `error` (see backend README for payloads).

- On `subscribe` the backend sends a `snapshot` per id, plus `candle_history` for every `settings.candle_timeframes`. Indices get REST-bootstrapped history. Other segments (options) get today's Redis-cached candles plus the live bar, with no REST calls (`MarketDataService.get_cached_candles`).
- The WS subscribe path subscribes the Dhan feed in **`quote`** mode. Frontend REST `POST /subscriptions` also uses `quote` (unified 2026-11-29).
- Frontend `WebSocketProvider` re-sends **all** ids on every (re)connect: default `"13"`, ids subscribed this session, and the persisted watchlist (`nalgo-subscriptions`).

## Option chain

| Method | Path | Body highlights |
|--------|------|-----------------|
| POST | `/api/v1/option-chain/expiry` | `underlying_scrip`, `underlying_seg` (e.g. `IDX_I`) |
| POST | `/api/v1/option-chain` | `underlying_scrip`, `expiry`, `n_strikes` (1–20) |

Caching: Redis key `oc:lots:v2:{scrip}:{seg}:{expiry}` holds the widest ATM ± `MAX_N_STRIKES` (20) window, already OI-enriched. Each caller gets its own `n_strikes` slice (`slice_around_atm`). An `asyncio.Lock` makes concurrent cache misses share one Dhan request. `oi_change` / `oi_tick_change` are computed once per real Dhan fetch, never on cache hits.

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
| GET | `/api/v1/strategies/S6_IC_STRANGLE/payoff?trade_id=` — includes `max_loss_pts` (IC) and `debit_stop_loss_pts` |

S6 detail carries `s6_rules`: VIX bands, spike pts, leg SL multiple, delta breach, debit multiplier, profit pct and hard exit, all from `config.py`. S1–S4 detail carries `rules` (`StrategyRules`: T1 exit %, stop %/₹, hold cap, hard exit, pending expiry, S4 RBT thresholds). The UI must read thresholds from these, never hardcode them.

Frontend mirror: `src/lib/api.ts`.

OpenAPI: `http://localhost:8000/docs` when backend is running.