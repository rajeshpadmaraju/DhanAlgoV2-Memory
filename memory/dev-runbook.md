---
name: dev-runbook
description: Local setup and run commands for NAlgo V2
---

# Dev runbook

## Prerequisites

Python 3.12+, Node 18+, Redis 7+ running locally.

## Backend

```bash
cd /Users/rajesh/Documents/GitHub/DhanAlgoBackendV2
cp .env.example .env          # fill Dhan + Redis
python3.13 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"       # build-backend: setuptools.build_meta in pyproject.toml
python -m scripts.download_instruments   # optional: startup auto-refreshes instruments.csv daily
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Tests: `pytest` (26 tests under `tests/`).

## Frontend

```bash
cd /Users/rajesh/Documents/GitHub/DhanAlgoV2
cp .env.local.example .env    # or .env.local
npm install
npm run dev                   # http://localhost:3000
```

## Running a market session (local Mac)

Paper trading still needs **live Dhan data** (WS feed + REST option chain/VIX). Only orders are simulated.

### 1. Before starting: token check

- The Dhan access token (JWT) lasts about **24h**. Generate it on Dhan web → DhanHQ Trading APIs, then put it in backend `.env` as `DHAN_ACCESS_TOKEN=`. Don't paste it in chat.
- Check: `GET https://api.dhan.co/v2/profile` with `access-token` + `client-id` headers → 200, `dataPlan: Active`. A 401 `DH-901` means the token has expired.
- The backend reads the token only at startup, so restart after replacing it.

### 2. Start (plugged in, lid open)

```bash
# Backend (no --reload during a session). Start it ONCE: check nothing is already on :8000.
cd ~/Documents/GitHub/DhanAlgoBackendV2
lsof -nP -iTCP:8000 -sTCP:LISTEN && echo "ALREADY RUNNING - stop it first"
# >> appends, one file per day: a restart must not wipe the earlier part of the session's log
nohup .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 >> logs/backend-$(date +%F).log 2>&1 &
echo $! > logs/backend.pid; caffeinate -ims -w $(cat logs/backend.pid) &

# Frontend (run `npm run build` first if code changed)
cd ~/Documents/GitHub/DhanAlgoV2
nohup npm start > logs/frontend.log 2>&1 &
echo $! > logs/frontend.pid
```

Open http://localhost:3000/strategies (API docs: http://localhost:8000/docs).

### 3. Verify it is live

- `curl http://127.0.0.1:8000/health` → 200.
- `logs/backend-YYYY-MM-DD.log` shows `Dhan feed connected` and `Tick #1: sid=13 …`.
- `GET /api/v1/strategies` → `engine_running: true` (`market_hours: true` during 09:15–15:30).
- Pre-market, "Intraday bootstrap empty" warnings are normal.
- **During the session, re-check now and then that it is still alive** (on 1 Dec it died silently at 12:19 and nobody noticed): `kill -0 $(cat logs/backend.pid) && echo alive`, and `tail -1 data/recordings/snapshots-$(date +%F).jsonl | cut -c1-40` should show a time under a minute old.
- Startup takes about 25s (loading the instrument master) with no output. That is normal; don't restart during it.

### 4. Stop

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2 && kill $(cat logs/backend.pid)   # caffeinate exits with it
cd ~/Documents/GitHub/DhanAlgoV2 && pkill -P $(cat logs/frontend.pid); kill $(cat logs/frontend.pid)
lsof -nP -iTCP:8000 -iTCP:3000 -sTCP:LISTEN    # should print nothing
```

### Timing

- Entry windows (IST): S4 09:45–14:45 · S3 10:00–14:30 · S6 10:00–11:30 and 13:00–14:00 (not after 13:30 Mon) · S1 10:30–14:00 · S2 11:00–13:30. Lunch 12:00–12:30 is blocked for S1–S4. No entries after 13:00 on expiry day.
- Hard exits: S2 14:00 · S6 14:30 · S3 14:45 · S1/S4 15:00.
- Starting by about 09:30 misses no entries. Index candles backfill from 09:15 at startup, but strategy option-chain history starts when the backend starts.

### Sleep / power

- A sleeping Mac pauses everything: no data, no snapshots, no exit checks. On wake, the feed reconnects and state reloads from Redis.
- `caffeinate -i` blocks idle sleep, and `-s` blocks system sleep **only on AC power**. **Closing the lid sleeps the Mac anyway**, unless you use clamshell mode (power + external display/keyboard), `sudo pmset -a disablesleep 1` (undo with `0`), or the Amphetamine app.
- Long term: run on a cloud VM (e.g. AWS ap-south-1) with auto start/stop. The token is still refreshed daily by hand.
- **Lid closed while traveling:** see **`travel-lid-closed-runbook.md`** (`pmset disablesleep`, hotspot, undo after 15:30).

### After a gap (sleep / network loss)

- **Built (2026-12-01):** if engine snapshots are more than 120s apart, the engine logs `StrategyEngine: X-min data gap ... resetting OI history` and re-warms: about 5 snapshots (2.5 min) before S1 can signal again. Pending signals and S4 flags are dropped. Open trades are kept and checked at the current price.
- Index chart: a frozen or stale NIFTY price is no longer stamped into new candles; a REST quote is used instead. The candles for the missed minutes are still missing (no backfill yet).
- Recoverable from Dhan: index/VIX/option candles via `/charts/intraday` (per-contract OI at 1-min probably, to be verified). **Not** recoverable: past full option-chain snapshots.
- Travel days: `sudo pmset -a disablesleep 1` before closing the lid, `0` after 15:30. Keep the hotspot connected.

### Session recording

Every engine snapshot (30s) is appended to `DhanAlgoBackendV2/data/recordings/snapshots-YYYY-MM-DD.jsonl`, which holds the full day for replay or analysis. `strat:history` in Redis is still only the last 90 snapshots.

## Verify

- `GET http://localhost:8000/health`
- Frontend sidebar: green “Feed connected” when WS up
- Swagger: `http://localhost:8000/docs`

## Common failures

| Symptom | Check |
|---------|--------|
| No instruments | `data/instruments.csv` exists |
| Option chain 401/403 | Refresh `DHAN_ACCESS_TOKEN` |
| WS red | Backend running, `NEXT_PUBLIC_WS_URL` |
| Redis errors | `redis-cli ping` |