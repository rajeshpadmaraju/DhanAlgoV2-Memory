---
name: travel-lid-closed-runbook
description: Run NAlgo backend with lid closed while traveling (pmset, hotspot, risks)
metadata:
  type: runbook
  repos: [DhanAlgoBackendV2]
---

# Travel day — backend with lid closed

Use when you need the **backend + Redis + strategy engine** to keep running on a Mac **after closing the lid** (screen off; processes continue). Frontend is optional for travel (strategies run in the backend).

## What `pmset` does

With `sudo pmset -a disablesleep 1`:

- Mac **stays awake** with the lid closed (display sleeps; compute does not).
- **Backend, Redis, and strategy engine** keep running — unlike normal lid-close sleep, which pauses everything.

Restore default after the session:

```bash
sudo pmset -a disablesleep 0
```

**Do not skip step 5 below.** Leaving `disablesleep 1` on means the Mac may never sleep again, including in a bag on non-travel days.

## Travel-day checklist

See also **`daily-market-routine.md`** (morning → office → 15:30).

1. **Start backend** with `scripts/backend.sh start` from **Mac Terminal** (`daily-market-routine.md`). Not Cursor AI.
2. **Refresh Dhan token** in `DhanAlgoBackendV2/.env` (`DHAN_ACCESS_TOKEN`) **before** start — JWT is ~24h; backend reads it only at startup. On **expiry days** or after overnight, assume token may be dead (401 `DH-901` on profile/chain).
3. **Before closing the lid:** `sudo pmset -a disablesleep 1` (Mac password).
4. **Phone hotspot** on; Mac connected to it before lid close.
5. Close lid and travel.
6. **After 15:30 IST (or when done for the day):** `sudo pmset -a disablesleep 0` and stop backend if desired (runbook stop commands).

## What can still go wrong

### Internet drops

- Mac stays awake but **no market data** while switching Wi‑Fi ↔ hotspot or in dead zones.
- **Dhan feed reconnect** is automatic with exponential backoff, capped at **60s** between attempts (`app/core/market_feed.py`: `_RECONNECT_BASE_DELAY = 2.0`, `_RECONNECT_MAX_DELAY = 60.0`).
- **Minutes without signal are lost** — no backfill of full option-chain snapshot history (see `dev-runbook.md` § gaps). Can leave intraday gaps similar to a sleep event, often shorter if reconnect is quick.

### Heat and battery

- Charge fully before travel.
- Avoid tight sleeves / poor airflow so heat can escape.

### Dead battery

- Everything stops — backend, Redis, strategies. No graceful exit unless the OS shuts down cleanly.

## Related memory

- `dev-runbook.md` — start/stop, token check, timing, sleep vs gaps, `caffeinate` on AC.
- `data-pipeline.md` — feed → aggregator → strategies.
- `backend-lifecycle.md` — what stays up in one process.

## Notes log

| Date | Note |
|------|------|
| 2026-12-01 | Expiry day: refresh token before open; example overnight expiry ~01:38 IST — new token in `.env` then restart backend. |