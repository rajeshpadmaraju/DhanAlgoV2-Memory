---
name: codebase-map
description: Where to find backend modules and frontend code
---

# Codebase map

## Backend — `DhanAlgoBackendV2/`

```
app/
  main.py                 # FastAPI app, lifespan, CORS, /health
  config/settings.py      # pydantic-settings singleton `settings`
  core/
    dhan_client.py        # Async Dhan REST (httpx)
    market_feed.py        # Dhan WebSocket consumer + binary decode
    nse_session.py        # NSE-related session helpers
    fno_lots.py             # F&O lot sizes
  api/v1/__init__.py      # Aggregates module routers under /api/v1
  modules/
    instruments/          # CSV master, search, FNO lookup
    market_data/          # aggregator, store, service, REST + ws_router
    option_chain/         # Dhan chain API + Redis cache
    subscriptions/        # Dynamic feed subscribe/unsubscribe
    auto_subscribe/       # Periodic ATM±N strike subscription
    oi_analysis/          # Intraday OI snapshots for analysis UI
    strategies/           # Paper engine, registry, router
      s6_ic_strangle/     # Regime, strikes, credit, execution, monitor
  infrastructure/
    redis_client.py
    websocket_manager.py  # Broadcast to frontend WS clients
scripts/download_instruments.py   # uses modules/instruments/downloader.py
tests/test_s6_*.py, test_strategies_s1_s4.py, test_bugfix_regressions.py, test_option_chain_cache.py, test_instrument_downloader.py
```

**Router registration:** `app/api/v1/__init__.py` — add new features as a module + include router.

## Frontend — `DhanAlgoV2/src/`

```
app/                      # Next.js App Router pages
  page.tsx                # Dashboard
  option-chain/
  watchlist/
  auto-watch/
  option-chain-analysis/
  strategies/             # list + [id] detail
components/
  layout/Sidebar.tsx      # Nav + WS status dot
  charts/                 # Candle, OI, volume panels
  option-chain/
  oi-analysis/
  strategies/             # S6 UI: VIX, regime, payoff, etc.
  auto-watch/
hooks/                    # useMarketWebSocket, useStrategies, …
store/                    # zustand: market, optionChain, subscriptions, autoSubscribe
lib/
  api.ts                  # All REST calls to backend
  oiAnalysis.ts
types/
```

**Single API client:** extend `lib/api.ts` for new REST endpoints; types in `types/`.