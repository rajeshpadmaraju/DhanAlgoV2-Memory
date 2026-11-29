---
name: instruments-and-ids
description: Dhan security IDs and instrument master CSV
---

# Instruments and security IDs

## Index defaults (`settings.py`)

| Instrument | Security ID | Segment |
|------------|-------------|---------|
| NIFTY 50 | 13 | IDX_I |
| BANK NIFTY | 25 | IDX_I |
| FIN NIFTY | 27 | IDX_I |
| MIDCAP NIFTY | 442 | IDX_I |

Options use **NSE_FNO** — resolve IDs via search/FNO endpoints.

## Master data

- Path: `{INSTRUMENTS_DIR}/instruments.csv` (and optional detailed CSV from download script).
- Loader: `modules/instruments/service.py` on startup.
- Download: `app/modules/instruments/downloader.py` (Dhan public CSV URLs). `scripts/download_instruments.py` fetches both CSVs manually.
- **Auto-refresh (since 2026-11-30):** at startup, `instruments.csv` is re-downloaded if it was not written today (IST). The download is atomic, and a failed download keeps the old file. Disable with `INSTRUMENTS_AUTO_REFRESH=false`.
- A stale CSV is silent: current expiries are missing and lot sizes fall back to the config value (65).

## API helpers

- `GET /api/v1/instruments/search?q=NIFTY`
- `GET /api/v1/instruments/fno/options?underlying=NIFTY&expiry=YYYY-MM-DD`

## Paper lot size

NIFTY lot in strategy params (`config.py`) uses 65 for display/P&L alignment with OI views — verify against current exchange lot if user updates for live trading.