---
name: ai-instructions
description: Mandatory workflow for agents on NAlgo (DhanAlgo V2)
metadata:
  type: meta
  repos: [DhanAlgoBackendV2, DhanAlgoV2, DhanAlgoV2-Memory]
---

# AI instructions

## Workflow

1. **Index first** — `memory/_INDEX.md` keyword table → open 1–3 memory files.
2. **Narrow source reads** — use `codebase-map.md` for exact paths; read those files only.
3. **Confirm contracts** — `api-contract.md` before changing REST/WS shapes; `frontend-map.md` before UI routes.
4. **After shipping** — update memory if behavior, routes, or architecture changed; refresh `_INDEX.md` keywords.

## This repo vs product repos

| | DhanAlgoV2-Memory | DhanAlgoBackendV2 / DhanAlgoV2 |
|--|-------------------|--------------------------------|
| Purpose | Context, rules, maps | Runnable application |
| Commit code? | Never | Yes |
| Secrets? | Never | `.env` local only |

## User expectations

- Minimize diff scope; match existing module patterns.
- Python 3.12+, Next.js 15 app router, dark UI in `layout.tsx`.
- Strategies are **paper** unless user asks for live trading integration.

## Plans (user rule, 2026-11-29)

- Every **finalized plan** goes into this repo as `memory/<topic>-plan-<yyyy-mm>.md`, with a status column per item. Add it to `_INDEX.md` and commit as `memory: <topic>`.
- Update item status (`todo` → `done` / `deferred`) as work lands, and record what actually changed.
- When a plan is fully done, set `status: done` in its frontmatter and fold any lasting architecture or contract changes into the topic files (`api-contract.md`, `strategies.md`, …).
- Strategy work: preserve each strategy's core idea unless the user explicitly asks to change it.

## When stuck

Search order: `_INDEX.md` → `codebase-map.md` → product repo grep → Dhan API docs (external).