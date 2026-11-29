---
name: frontend-map
description: Next.js routes, hooks, and state for DhanAlgoV2
---

# Frontend map

Stack: Next.js 15 App Router, React 19, Tailwind 4, Zustand, TanStack Query (`app/providers.tsx`).

## Routes (`src/app/`)

| Path | Purpose |
|------|---------|
| `/` | Dashboard — index tickers + main chart |
| `/option-chain` | Chain table + expiry selector |
| `/watchlist` | Subscribed instruments + mini charts |
| `/auto-watch` | Auto-subscribe strike sidebar |
| `/option-chain-analysis` | OI heatmap, flow, snapshots |
| `/strategies` | Strategy list |
| `/strategies/[id]` | Strategy detail (S6-heavy UI) |

Nav source: `components/layout/Sidebar.tsx` — keep in sync when adding pages.

## Data layer

| File | Role |
|------|------|
| `lib/api.ts` | REST client |
| `hooks/useMarketWebSocket.tsx` | WS connection, status for sidebar |
| `hooks/useStrategies.ts` | Strategy list/detail |
| `hooks/useOptionChain.ts` | Chain fetch |
| `hooks/useSubscriptions.ts` | Subscribe/unsubscribe |
| `hooks/useAutoSubscribe.ts` | `useAutoSubscribePolling` (mounted once in `providers.tsx`) + read-only `useAutoSubscribe` selector |
| `hooks/useOIHistory.ts` | OI analysis page |

## Stores (Zustand)

- `marketStore.ts` — live ticks/candles
- `optionChainStore.ts` — chain UI state
- `subscriptionStore.ts` — persisted watchlist (localStorage)
- `autoSubscribeStore.ts` — auto-watch UI

## S6 UI components

Under `components/strategies/`: `VIXGauge`, `RegimeIndicator`, `IronCondorPayoff`, `S6PositionLegs`, `S6ExitMonitor`, `StraddleDecayChart`, `PCRChart`, etc.

Types: `types/strategies.ts`, `types/market.ts`, `types/optionChain.ts`.