---
name: repos-and-paths
description: Local paths and GitHub remotes for NAlgo V2
---

# Repos and paths

## Primary (use these)

| Role | GitHub | Local path |
|------|--------|------------|
| Backend | `rajeshpadmaraju/DhanAlgoBackendV2` | `/Users/rajesh/Developer/DhanAlgoBackendV2` (real folder since 2026-12-03; `~/Documents/GitHub/DhanAlgoBackendV2` is a symlink to it) |
| Frontend | `rajeshpadmaraju/DhanAlgoV2` | `/Users/rajesh/Documents/GitHub/DhanAlgoV2` |
| AI memory | `rajeshpadmaraju/DhanAlgoV2-Memory` | `/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory` |

## Legacy (same code lineage)

| GitHub | Notes |
|--------|--------|
| `rajeshpadmaraju/DhanAlgoBackend` | Same `main` commit as BackendV2 as of 2026-07-13 |
| `rajeshpadmaraju/DhanAlgo` | Same `main` commit as DhanAlgoV2 as of 2026-07-13 |

## Other folder on disk

- `Dhan_v2` — empty git repo (no commits); not part of NAlgo app.

## Default ports

| Service | Port |
|---------|------|
| Backend HTTP/WS | 8000 |
| Frontend dev | 3000 |
| Redis | 6379 |

## Package names

| Repo | `pyproject` / `package.json` name |
|------|-----------------------------------|
| Backend | `nalgo-backend` |
| Frontend | `nalgo-frontend` |