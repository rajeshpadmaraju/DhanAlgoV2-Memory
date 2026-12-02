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

**Short checklist:** `daily-market-routine.md` (token → `backend.sh start` → status → travel pmset → stop).

Paper trading still needs **live Dhan data** (WS feed + REST option chain/VIX). Only orders are simulated.

### 1. Before starting: token check

- The Dhan access token (JWT) lasts about **24h**. Generate it on Dhan web → DhanHQ Trading APIs, then put it in backend `.env` as `DHAN_ACCESS_TOKEN=`. Don't paste it in chat.
- Check: `GET https://api.dhan.co/v2/profile` with `access-token` + `client-id` headers → 200, `dataPlan: Active`. A 401 `DH-901` means the token has expired.
- The backend reads the token only at startup, so restart after replacing it.

### 2. Start — ALWAYS from the Mac's Terminal app, never via Cursor AI / any AI agent

**Why:** on 1 Dec the start command was given to Cursor's AI. The agent kills its child processes when a command returns, so every backend start died 5–40s later, silently. The last one died at 12:19, which lost the rest of the day (see `session-2026-12-01.md`).

The backend runs as a **launchd job** (`scripts/backend.sh`, added 2026-12-02). It's owned by macOS, not by a terminal, so closing Terminal/Cursor doesn't stop it. It restarts by itself if it crashes (`KeepAlive`), and it runs under `caffeinate -ims`. It is **not** loaded at login; it runs only after `start`.

**Folder location (2026-12-03):** launchd jobs whose program or log paths are inside `~/Documents` fail with exit 78 (EX_CONFIG). This is macOS privacy protection (TCC): launchd itself can't open those paths, and Full Disk Access can't be granted to launchd. That is why the 2 Dec 09:05 auto-start failed. The backend now lives at `~/Developer/DhanAlgoBackendV2`. `~/Documents/GitHub/DhanAlgoBackendV2` is a symlink to it, so old commands still work. `backend.sh` resolves the real path with `pwd -P`, so the plists it writes never point into Documents. The `.venv` was rebuilt at the new path because venv scripts hard-code absolute paths. After any future move, rebuild the `.venv`, then re-run `schedule-on`.

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2
scripts/backend.sh start      # ~30s to be ready
scripts/backend.sh status     # job loaded? /health OK? last engine snapshot time
scripts/backend.sh restart    # after pasting the new daily token into .env
scripts/backend.sh stop       # after 15:30
scripts/backend.sh logs       # follow logs/backend.log (appended, never truncated)

# Frontend (optional; the engine doesn't need it). Run `npm run build` first if code changed.
cd ~/Documents/GitHub/DhanAlgoV2 && nohup npm start >> logs/frontend.log 2>&1 &
```

Travel days: `sudo pmset -a disablesleep 1` before closing the lid, `sudo pmset -a disablesleep 0` after 15:30 (verified working on 1 Dec). A network drop is fine: the feed reconnects by itself.

Open http://localhost:3000/strategies (API docs: http://localhost:8000/docs).

### 2b. Automatic daily schedule (added 2026-12-02)

`scripts/backend.sh schedule-on` (run once, from Terminal.app) installs two LaunchAgents in `~/Library/LaunchAgents`, `com.dhanalgo.schedule-start` and `com.dhanalgo.schedule-stop`. They survive reboots; remove them with `schedule-off`.
- **Mon–Fri 09:05 → `auto-start`:**
  - skips dates listed in `scripts/nse_holidays.txt` (user maintains it from NSE's list);
  - skips if it is already past 15:30 (launchd runs missed jobs on wake);
  - checks the Dhan token (`/v2/profile`). If expired, it shows a macOS notification and doesn't start;
  - otherwise it starts and notifies.
- **Mon–Fri 15:35 → `auto-stop`:** stops and notifies.
- History in `logs/schedule.log`. `status` shows the schedule state and token validity.

Still manual:
1. **The daily Dhan token (~24h).** If it's pasted the night before, it expires before the next session. Paste it in the morning, then run `scripts/backend.sh start` (or let 09:05 pick it up if pasted before then).
2. **Sleep:** the job runs only while the Mac is awake. A missed 09:05 fires at the next wake (before 15:30). Lid closed overnight = no start until the lid is opened. `disablesleep` needs sudo, so it stays manual.
3. **Overnight on charger (recommended vs bright screen all night):** Battery → **Prevent automatic sleeping on power adapter when the display is off**; Lock Screen → display off ~**10 min**. Mac stays awake, screen dark — see `daily-market-routine.md` § overnight.

### 2c. Daily report and replay (added 2026-12-02)

- **Report:** written automatically by the 15:35 auto-stop to `data/reports/report-YYYY-MM-DD.md`, with a notification showing trades and P&L. By hand: `scripts/backend.sh report [DATE]`.
- **Replay** a recorded day offline (never touches Redis or the running backend):
  `.venv/bin/python -m scripts.replay 2026-12-01` (settings from `.env`)
  `… --limits on --lots 0` (production settings) · `… --strategies S1_FADE` · `… --set OIM_BUILD_THRESHOLD=1` (what-if on a config constant) · `--out data/reports/replay-x.md`.
  Recordings only exist from 1 Dec 2026 (10:41–12:17); the first full day should be 2 Dec.

### 3. Verify it is live

- `scripts/backend.sh status` → `launchd job: loaded`, `health: OK`, and (09:15–15:30) a last engine snapshot under a minute old.
- `logs/backend.log` shows `Dhan feed connected` and `Tick #1: sid=13 …`.
- Pre-market, "Intraday bootstrap empty" warnings are normal.
- Check `status` again after coming back from travel.

### 4. Stop

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2 && scripts/backend.sh stop
lsof -nP -iTCP:8000 -iTCP:3000 -sTCP:LISTEN    # should print nothing (stop the frontend with: pkill -f "next start")
```

### Timing

- Entry windows (IST): S4 09:45–14:45 · S3 10:00–14:30 · S6 10:00–11:30 and 13:00–14:00 (not after 13:30 Mon) · S1 10:30–14:00 · S2 11:00–13:30. Lunch 12:00–12:30 is blocked for S1–S4. No entries after 13:00 on expiry day.
- Hard exits: S2 14:00 · S6 14:30 · S3 14:45 · S1/S4 15:00.
- Starting by about 09:30 misses no entries. Index candles backfill from 09:15 at startup, but strategy option-chain history starts when the backend starts.

### Sleep / power

- A sleeping Mac pauses everything: no data, no snapshots, no exit checks. On wake, the feed reconnects and state reloads from Redis.
- `caffeinate -i` blocks idle sleep, and `-s` blocks system sleep **only on AC power**. **Closing the lid sleeps the Mac anyway**, unless you use clamshell mode (power + external display/keyboard), `sudo pmset -a disablesleep 1` (undo with `0`), or the Amphetamine app.
- **At home on charger:** prefer **display off + prevent sleep on adapter when display is off** (`daily-market-routine.md`) over leaving the screen lit overnight.
- Long term: run on a cloud VM (e.g. AWS ap-south-1) with auto start/stop. The token is still refreshed daily by hand.
- **Lid closed while traveling:** see **`travel-lid-closed-runbook.md`** (`pmset disablesleep`, hotspot, undo after 15:30).

### After a gap (sleep / network loss)

- **Built (2026-12-01):** if engine snapshots are more than 120s apart, the engine logs `StrategyEngine: X-min data gap ... resetting OI history` and re-warms: about 5 snapshots (2.5 min) before S1 can signal again. Pending signals and S4 flags are dropped. Open trades are kept and checked at the current price.
- Index chart: a frozen or stale NIFTY price is no longer stamped into new candles; a REST quote is used instead. **Missed candles are refilled from Dhan within about a minute** of the feed coming back (D6, log `Gap backfill: …`); reload the chart to see them.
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
**Schedule tested end to end (2026-12-03 00:53):** a temporary `schedule-on 00:53 00:58` auto-started the backend from launchd (health OK) and auto-stopped it with the report written. Then it was restored with `schedule-on` (09:05 / 15:35). `scripts/backend.sh schedule-on HH:MM HH:MM` sets other times for a test; plain `schedule-on` restores the defaults. The Mac must be awake at 09:05: charger in and lid open, or `disablesleep 1`. A sleeping Mac runs the job late, on wake.

**Branches (2026-12-03):** the scheduled backend runs whatever is checked out in `~/Developer/DhanAlgoBackendV2` when it starts at 09:05. A restart (or a crash plus KeepAlive) picks up the checked-out code at that moment. So don't switch branches during market hours. Switch before 09:05, or stop, switch, then start. The exit-fill-model work is on branches `ExitRuleV1` and `Working-BRANCH_v1` (commit 4f33b56); `main` is at 2bca8c8 (S6 warm-up only).

**Tick recording (from 2026-12-03):** every priced feed tick (index, VIX, subscribed option legs, held contracts) is saved to `data/recordings/ticks-YYYY-MM-DD.csv.gz`, with columns `recv_ms,sid,ltp,ltt,ltq,volume`.
- Buffered and appended every 5s as gzip members; read it with `gzip.open(path, "rt")`.
- Code: `app/modules/market_data/tick_recorder.py`, wired in `StrategyService.start/stop`.
- Switch: `TICK_RECORDING_ENABLED` (default true).
- Expect roughly 900k ticks a day. Before 3 Dec no ticks were stored, only the 30s snapshots.
- **Purpose:** replay exits (stops, targets, fills) at tick level after the close. The replay tool does not use the ticks yet; that is the next step.
