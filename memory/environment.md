---
name: environment
description: Environment variables for backend and frontend (no secret values)
---

# Environment

Never copy real values into this memory repo.

## Backend — `DhanAlgoBackendV2/.env`

From `.env.example`:

| Variable | Purpose |
|----------|---------|
| `DHAN_CLIENT_ID` | Dhan portal API client ID |
| `DHAN_ACCESS_TOKEN` | Dhan JWT (refresh from web.dhan.co) |
| `REDIS_URL` | Default `redis://localhost:6379/0` |
| `HOST` / `PORT` | Default `0.0.0.0` / `8000` |
| `DEBUG` | Verbose logging |
| `ALLOWED_ORIGINS` | JSON list for CORS (Next dev URL) |
| `TICK_HISTORY_SIZE` | In-memory tick window |
| `CANDLE_TIMEFRAMES` | e.g. `["1m","5m","15m"]` |
| `OPTION_CHAIN_CACHE_TTL` | Redis TTL seconds |
| `INSTRUMENTS_DIR` | Default `data` |

Additional keys exist on `Settings` in `config/settings.py` (auto-subscribe, OI intervals, default security IDs) — use env override if added to pydantic model.

## Frontend — `DhanAlgoV2/.env`

From `.env.local.example`:

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` |
| `NEXT_PUBLIC_WS_URL` | `ws://localhost:8000` |
| `NEXT_PUBLIC_NIFTY_SECURITY_ID` | `13` |
| `NEXT_PUBLIC_BANKNIFTY_SECURITY_ID` | `25` |

## Runtime data

- `data/instruments.csv` — gitignored; auto-refreshed at startup when not from today (`INSTRUMENTS_AUTO_REFRESH`, default true), or `python -m scripts.download_instruments`.