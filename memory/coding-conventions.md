---
name: coding-conventions
description: Conventions for AI and human edits on NAlgo
---

# Coding conventions

## General (AI)

- Smallest correct diff; no unrelated refactors.
- Match existing module layout: `router.py`, `service.py`, `models.py`, `store.py` where present.
- Python: type hints, `from __future__ import annotations` where files already use it.
- No secrets in commits or memory docs.

## Backend

- Import `settings` from `app.config.settings` — singleton only.
- New REST features: new router under `app/modules/<feature>/`, register in `app/api/v1/__init__.py`.
- WS changes: `modules/market_data/router.py` + `websocket_manager.py`.
- Strategy logic stays in `strategies/`; S6 stays under `s6_ic_strangle/`.

## Frontend

- Add API methods to `lib/api.ts`; types in `types/`.
- New page: `src/app/<route>/page.tsx` + `Sidebar.tsx` nav entry.
- Client components: `"use client"` when using hooks.

## Tests

- Backend: pytest in `tests/` — add S6/strategy tests when changing signal math.
- UI colour convention: **CE = red, PE = green** everywhere (resistance / support). Green/red for P&L and price change means up/down, which is a separate convention.
- Frontend: `npm run type-check`, `npm run lint` (`eslint .`, flat config `eslint.config.mjs`; keep it at zero warnings), `npm run build`.

## pyproject note

Editable install requires `build-backend = "setuptools.build_meta"` (not `setuptools.backends.legacy`).