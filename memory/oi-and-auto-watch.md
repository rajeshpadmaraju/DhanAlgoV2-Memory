---
name: oi-and-auto-watch
description: OI analysis snapshots and auto-subscribe
---

# OI analysis and auto-subscribe

## OI analysis (`modules/oi_analysis/`)

- Background task started in `main.py`: `oi_analysis_service.start()`.
- Interval: `settings.oi_snapshot_interval_sec` (default 180s).
- Strike window: ATM ± `oi_snapshot_n_strikes` (default 15).
- Powers **Option Chain Analysis** page (`/option-chain-analysis`).
- API: `GET /api/v1/oi-analysis/history?expiry=`
- Frontend: `lib/oiAnalysis.ts`, charts under `components/oi-analysis/`.

## Auto-subscribe (`modules/auto_subscribe/`)

- Periodic during NSE hours: `auto_subscribe_interval_sec` (default 1800).
- Subscribes ATM ± `auto_subscribe_n_strikes` on underlying `auto_subscribe_underlying_scrip` (default 13 = NIFTY).
- UI: `/auto-watch` — `AutoStrikeSidebar`, `StrikeDetailPanel`.
- API: `GET /api/v1/auto-subscribe/status`, `POST /api/v1/auto-subscribe/run`.

Both depend on **instruments CSV** loaded and active **subscriptions** + Dhan feed.