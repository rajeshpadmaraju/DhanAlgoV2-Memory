# Agent instructions (NAlgo / DhanAlgo V2)

You are working on **NAlgo** — a personal live trading UI + backend over **Dhan** market data. Paper strategies only unless the user explicitly extends to live orders.

## First step (always)

1. Read `memory/_INDEX.md`.
2. Open the linked memory files for the task (routes, API, strategies, etc.).
3. Only then read source in `DhanAlgoBackendV2` / `DhanAlgoV2`.

## Hard rules

- **Do not start/stop the trading backend** via the agent shell for live sessions. User runs `scripts/backend.sh` from **Mac Terminal** (`memory/daily-market-routine.md`). Agent may diagnose via read-only checks only unless user explicitly asks otherwise.
- **Never** commit secrets into this memory repo or paste real tokens into docs.
- **Paper trading** — `app/modules/strategies` does not place live Dhan orders (see `config.py` header).
- **Backend module layout** — one feature ≈ one folder under `app/modules/<name>/` (router, service, models, store).
- **API prefix** — REST is `/api/v1/*`; market WebSocket is `/ws/market` (no v1 prefix).
- **Settings** — use `from app.config.settings import settings`; do not construct `Settings()` in app code.
- **Frontend API** — use `src/lib/api.ts`; env `NEXT_PUBLIC_API_URL` / `NEXT_PUBLIC_WS_URL`.
- **Imports** — top of file only (no inline imports) in Python/TS unless circular deps are documented.
- **TypeScript** — exhaustive `switch` on unions with `never` in default case.

## Common tasks → memory files

| Task | File |
|------|------|
| Where is X? | `memory/codebase-map.md` |
| Run locally | `memory/dev-runbook.md` |
| REST/WS | `memory/api-contract.md` |
| Strategies S1–S6 | `memory/strategies.md`, `memory/s6-iron-condor-strangle.md` |
| Tick → candle → WS | `memory/data-pipeline.md` |
| Env vars | `memory/environment.md` |

Full index: `memory/_INDEX.md`.