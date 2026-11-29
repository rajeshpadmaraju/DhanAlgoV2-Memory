# DhanAlgo V2 — AI Memory

Persistent context for coding agents working on **NAlgo** (live trading platform on Dhan). Read this repo **before** scanning full codebases.

## Quick start for AI

1. Open **[memory/_INDEX.md](./memory/_INDEX.md)** — master index (topics, keywords, file map).
2. Read **[memory/00-ai-instructions.md](./memory/00-ai-instructions.md)** — mandatory workflow and rules.
3. Load only the memory files the index points to for the current task.

## Product repos (code lives here, not in this repo)

| Repo | Local path | Stack |
|------|------------|--------|
| Backend | `/Users/rajesh/Documents/GitHub/DhanAlgoBackendV2` | Python 3.12+, FastAPI, Redis, Dhan API |
| Frontend | `/Users/rajesh/Documents/GitHub/DhanAlgoV2` | Next.js 15, React 19, Zustand, TanStack Query |

Legacy duplicates (same commit as V2): `DhanAlgoBackend`, `DhanAlgo` on GitHub — prefer **V2** repos for new work.

## What this repo contains

- **No application code** — only notes, maps, contracts, and agent rules.
- **No secrets** — never commit `.env`, tokens, or credentials here.

## Updating memory

When you ship a non-trivial feature or change architecture:

1. Update or add a file under `memory/`.
2. Add or refresh the bullet in `memory/_INDEX.md` (keywords + one-line description).
3. Commit in this repo with message `memory: <topic>`.

## Cursor

Optional project rule: `.cursor/rules/read-memory-first.mdc` — reminds agents to consult `_INDEX.md` first.