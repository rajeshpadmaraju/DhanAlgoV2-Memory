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
- Download: `scripts/download_instruments.py` — Dhan public CSV URLs (see script).

## API helpers

- `GET /api/v1/instruments/search?q=NIFTY`
- `GET /api/v1/instruments/fno/options?underlying=NIFTY&expiry=YYYY-MM-DD`

## Paper lot size

NIFTY lot in strategy params (`config.py`) uses 65 for display/P&L alignment with OI views — verify against current exchange lot if user updates for live trading.