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

**Optional — hands-off start:** run once from Terminal: `scripts/backend.sh schedule-on` (Mon–Fri **09:05** start, **15:35** stop; see `dev-runbook.md` § 2b). You still paste a **fresh token** each morning before 09:05 (or start manually if the token job skips).

## Overnight on charger (09:05 schedule, dark display)

Avoid leaving the **screen on all night** — extra power and heat for no benefit (it won't damage the display, but it's wasteful). Prefer **display off, Mac still awake on power**:

1. **System Settings → Battery → Options** — turn on **Prevent automatic sleeping on power adapter when the display is off** (wording may vary slightly by macOS version).
2. **System Settings → Lock Screen** — set display to turn off after **~10 minutes**.
3. Keep the Mac on the **charger** overnight with the lid **open** (or clamshell with external display if you use that).

**One-shot from Terminal** (same effect as 1–2 on AC; prompts for sudo):

```bash
cd ~/Documents/GitHub/DhanAlgoBackendV2
scripts/mac_power_for_schedule.sh
scripts/mac_power_for_schedule.sh open-gui   # optional: open Battery + Lock Screen to verify toggles
```

Result: screen dark, system stays awake, **`com.dhanalgo.schedule-start` at 09:05** can run. Still paste the token before 09:05 — a token pasted the night before often expires before open.

**Not for travel:** lid closed overnight still sleeps unless you use `sudo pmset -a disablesleep 1` (`travel-lid-closed-runbook.md`).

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