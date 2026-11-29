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