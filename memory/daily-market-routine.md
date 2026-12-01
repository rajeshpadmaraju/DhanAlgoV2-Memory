---
name: daily-market-routine
description: Copy-paste daily checklist — token, backend.sh, travel pmset (use Mac Terminal)
metadata:
  type: runbook
  repos: [DhanAlgoBackendV2]
---

# Daily market routine (IST)

**Use the Mac Terminal app** — not Cursor AI / agent shell. Agent-started backends can die when the tool session ends (see `session-2026-12-01.md`). Prefer **`scripts/backend.sh`** (launchd + caffeinate).

## Morning (before / by ~09:30)

1. Paste the new Dhan JWT into `~/Documents/GitHub/DhanAlgoBackendV2/.env` as `DHAN_ACCESS_TOKEN=` (from [web.dhan.co](https://web.dhan.co) → API). Never commit or paste token in chat/memory.
2. Open **Terminal** (not Cursor):

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2
scripts/backend.sh start
```

3. Wait **~30 seconds** (instrument CSV load), then:

```bash
scripts/backend.sh status
```

Expect: launchd job loaded, `/health` OK, Dhan feed / ticks in `logs/backend.log` (`scripts/backend.sh logs`).

If you changed `.env` after a previous start: `scripts/backend.sh restart`.

## Travel day (commute, lid closed)

Before closing the lid:

```bash
sudo pmset -a disablesleep 1    # Mac password; screen off, Mac stays awake
```

- Connect Mac to **phone hotspot** before lid close.
- Frontend optional — strategies run in the backend.

## At the office (sanity check)

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2
scripts/backend.sh status
```

If not OK: check hotspot/Wi‑Fi, then `scripts/backend.sh logs` and token (401).

## After session (after **15:30 IST**)

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2
scripts/backend.sh stop
sudo pmset -a disablesleep 0     # don't skip — restores normal sleep
```

## Quick reference

| Command | Purpose |
|---------|---------|
| `scripts/backend.sh start` | Start launchd job |
| `scripts/backend.sh status` | Health + job state |
| `scripts/backend.sh restart` | After new token in `.env` |
| `scripts/backend.sh stop` | End of day |
| `scripts/backend.sh logs` | Tail `logs/backend.log` |

## Related

- `dev-runbook.md` — full session notes, timing, gaps.
- `travel-lid-closed-runbook.md` — risks (hotspot drops, battery).