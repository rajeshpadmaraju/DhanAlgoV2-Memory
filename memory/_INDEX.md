# Memory index — DhanAlgo V2 / NAlgo

**AI agents: start here.** Use the keyword table to pick files; avoid whole-repo search unless the index has no match.

## Keyword lookup

| Keywords | File |
|----------|------|
| agent rules, workflow, first steps | `00-ai-instructions.md` |
| NAlgo, overview, stack, repos, V1 vs V2 | `project-overview.md` |
| paths, GitHub remotes, folder layout | `repos-and-paths.md` |
| backend modules, file tree, where to edit | `codebase-map.md` |
| startup, lifespan, uvicorn, redis, csv | `backend-lifecycle.md` |
| ticks, candles, websocket, dhan binary feed | `data-pipeline.md` |
| REST, websocket messages, option chain, subscriptions | `api-contract.md` |
| routes, pages, hooks, components, zustand | `frontend-map.md` |
| S1 S2 S3 S4 S6 S7, paper trading, registry | `strategies.md` |
| iron condor, strangle, VIX, regime, S6 | `s6-iron-condor-strangle.md` |
| OI analysis, snapshots, auto-subscribe | `oi-and-auto-watch.md` |
| env, dhan credentials, redis, cors | `environment.md` |
| setup, test, run backend frontend, market session start/stop, token, sleep/gaps | `dev-runbook.md` |
| travel, lid closed, pmset, disablesleep, hotspot, away from desk | `travel-lid-closed-runbook.md` |
| daily routine, morning, backend.sh, terminal, start status stop, office | `daily-market-routine.md` |
| overnight, charger, display off, 09:05 schedule, battery settings | `daily-market-routine.md` |
| conventions, PR scope, tests | `coding-conventions.md` |
| security id, NIFTY 13, BANKNIFTY 25, segments | `instruments-and-ids.md` |
| bugs, known issues, fix plan, status, backlog | `bugfix-plan-2026-11.md` |
| B1-B9, Bollinger Bands strategies, bollinger page, strategy group | `b-strategies-2026-12-24.md` |
| S18, near-expiry pullback, expiry day and the day before, hold to 15:10 | `s18-expiry-pullback-2026-12-26.md` |
| Bollinger Bands, strategy finder, test a new idea, luck check | `bollinger-finder-2026-12.md` (tool: `research/strategy_finder/`) |
| AVWAP, anchored VWAP, option-volume average price, pullback / reclaim / stretch / pinned | `avwap-finder-2026-12.md` (idea file: `research/strategy_finder/ideas/avwap.py`) |
| AV1-AV5, AVWAP strategies, avwap page, week line, option volume from recordings | `avwap-strategies-2026-12-27.md` |
| crypto, Bitcoin, Ethereum, Binance.US, paper trader (NOT part of NAlgo) | separate repo `/Users/rajesh/Developer/crypto-paper-trader` (GitHub `crypto-paper-trader`, private); its README has everything |
| plans, finalized plan, where plans live | `00-ai-instructions.md` (Plans section) |

## Files (canonical list)

- `00-ai-instructions.md` — How agents should use this repo and product repos.
- `project-overview.md` — What NAlgo is; backend/frontend split; paper vs live.
- `repos-and-paths.md` — GitHub names, local paths, duplicate legacy repos.
- `codebase-map.md` — Backend `app/` module map + frontend `src/` map.
- `backend-lifecycle.md` — `main.py` lifespan order and shutdown.
- `data-pipeline.md` — Dhan WS → aggregator → Redis/WS broadcast.
- `api-contract.md` — Versioned REST + `/ws/market` protocol summary.
- `frontend-map.md` — Next.js app routes and key hooks/stores.
- `strategies.md` — Strategy registry S1–S8 and engine overview (S7 = expiry-day momentum scalp; S8 = context-aware picker; V3/V4/V5 = paper trials of V2; day stop ₹1,000 per lot, S7 ₹2,000). All paper except S1_FADE_V2.
- `s6-iron-condor-strangle.md` — S6 package layout and endpoints.
- `s6-study-2026-12-18.md` — S6 in December (+34.5k, 8 trades) and on 2025 and 2026 (no proven edge; 10%/15% targets make no reliable difference).
- `oi-and-auto-watch.md` — OI analysis + auto-subscribe behavior.
- `environment.md` — Env vars (names only; values in local `.env`).
- `dev-runbook.md` — Install, instruments CSV, run, test, market session.
- `travel-lid-closed-runbook.md` — Lid-closed travel: pmset, hotspot, reconnect limits, undo sleep.
- `daily-market-routine.md` — Day checklist: token → `backend.sh` (Terminal) → travel pmset → stop.
- `coding-conventions.md` — Style and change discipline for AI edits.
- `instruments-and-ids.md` — Default indices, segments, instrument CSV.
- `session-2026-11-30.md` — First live paper session: coverage, trades, anomalies, proposed fixes.
- `session-2026-12-01.md` — Expiry-day session: only 10:41–12:19 captured (Mac asleep, backend died), 3 S1 trades −₹843.7, D5 proposal.
- `session-2026-12-02.md` — +₹22,457 paper (S1 8 trades, S6 +12,194); missed 09:15–10:51 (TCC), 19-min network loss handled; S1 exits are OI noise, S3/S4 cannot fire as configured, S6 cold-start bug, open decisions.
- `session-2026-12-03.md` — +₹43,297 paper (S1 8 trades +36,381, S6 +6,916); first scheduled auto-start; replay says keep S1 wall-collapse exit and 15-min pause; AutoSubscribe 09:38 delay fixed; production settings +2,799.
- `session-2026-12-04.md` — +₹5,645 gross / +₹2,495 net (charges ₹3,149); S1 first PE fades lost (−17,102), S6 +15,977, S4 first trade +3,565 live vs −19,337 replay (needs tick replay); network drop 13:40–13:58; prod ≈ −1,150 net. S1 V2 experiment copy built (`S1_FADE_V2`): V1 frozen, all fade changes go to V2.
- `session-2026-12-08.md` — first 10-lot live day: live S1 V2 +₹1,157 gross / ≈+₹387 net, all fills first limit, live beat paper +₹2,438; paper V1 −20,274, V2 −2,050, S3 +5,560. V2 trend-filter what-if (6 days): no variant better on every day → NOT adopted; revisit after more data.
- `session-2026-12-09.md` — first 20-lot live day: net ≈ +₹17.2k; two hand sells; Dhan rejected the algo's exit because a manual SELL limit was resting (naked-short margin) → halt; fix proposed (check /orders before selling).
- `exit-study-2026-12-09.md` — tick-by-tick study of V2 exits: targets/trailing/tight stops/breakeven-after-dip all worse; only 'wait ≤3 min for a bounce when a SMALL loser (≤3% down) gets the wall-collapse signal' helps (+20.7k on 37 trades). Not implemented.
- `profit-target-study-2026-12-10.md` — S1_FADE_V5 (V2 + one 4.9% limit target, paper): smoother but smaller (+14.9k vs V2 +26.3k); every target / half-exit / break-even / trailing variant tested; day stop ₹1,000 per lot on every strategy and its effect per strategy (hurts V4; hurt S7 until S7 got its own ₹2,000 on 11 Dec); the S7 test and the 1 Dec data-gap caveat.
- `adaptive-picker-2026-12-10.md` — market context (regime scorecard, OI flow, yardstick from the last 5 days, 2-minute confirmation of a new regime) and S8_ADAPTIVE, the context-aware picker (paper): trend readings did not predict direction; backtest +86.2k with one −19.1k day, half from two expiry mornings; what the result does and does not show.
- `session-2026-12-11-market.md` — 11 Dec, first live day of S8 (10 lots): live net +29,485, 3 of 5 sold by hand; V2 paper −15,494; S8 skipped V2's morning losers.
- `session-2026-12-14.md` — 14 Dec live S8 −31,330 (20 lots): why the two losing QUIET trades were taken; QUIET loses over 1-14 Dec, normal fade wins.
- `new-strategies-2026-12-15.md` — six new paper strategies S9-S14 (OI surge, candle break, two-hour trend, snap back, writer flow, surge+flow): rules, shared exit, in-sample replay, caveats.
- `strategy-comparison-2026-12-15.md` — S1-S8 day by day: V4/S8 vs V2/V3/V5 are two weakly related families, not opposites; role of the day stop on 11 Dec; pairs at half size.
- `v3-plus-s8-2026-12-15.md` — every way of combining V3 and S8; best single strategy = S8 picks, V3 exits, expiry mornings kept (+134.9k, worst day −10.1k); 5+5 side by side is the smoothest.
- `signal-audit-2026-12-15.md` — why the 14 Dec S8 losers were taken: checks that pass on a tie or on noise, PCR jumps when the strike window moves; warnings separate winners from losers in the list but not as replayed rules.
- `session-2026-12-15-market.md` — 15 Dec expiry: S8 live −6,728 against paper +13,137 (unfilled buys, a manual sell order that held off the stop); momentum study.
- `data-speed-2026-12-16.md` — data path timed: prices live, OI changes only once a minute at the source, 1.5 s to order; reacting faster is not worth much.
- `paper-vs-live-2026-12-16.md` — 43 live signals against their paper copies: live fills are better than paper; gaps are missed expiry buys, manual mode without a stop, no exchange-side stop.
- `historical-data-sources-2026-12-16.md` — Dhan gives 5 years of 1-minute option history with OI on the existing account; checked against our recording; how to call it.
- `two-year-retest-2026-12-16.md` — **read first**: on 482 days every existing strategy loses; December was the exception; recommendation: stop live.
- `session-2026-12-11.md` — night of 10/11 Dec: S7 day stop ₹2,000, day-by-day table of every strategy, confirmation rule for S8, review findings fixed (a missing import that would have broken every strategy page), 452 tests; nothing committed or deployed yet.
- `session-2026-12-10.md` — worst live day (−38.7k, 20 lots); V2 over 8 days has no proven edge (t 0.53); entry-filter study (momentum rule rejected; range + not-against-move kept) → S1_FADE_V4 paper; day-stop and sizing recommendations.
- `october-pattern-2026-12-26.md` — why S11 won on 19 and 26 Oct 2026; swing reversal fails on 2022-2026; lead: near-expiry pullback held to 15:10 (+15 lakh, t 2.55, weak since Tuesday expiry); built as S18.
- `s18-expiry-pullback-2026-12-26.md` — S18_EXPIRY_PULLBACK (paper only, built 26 Dec 2026): the rule, how it is built, real engine on 2022-2026 (+14.1 lakh, t 2.44, +1.1 without the best 10 days; 2025 and December 2026 negative); deployed 26 Dec 2026 (backend 9dccfb1, website ca2054e).
- `oi-direction-2026-12-20.md` — new strategy level 2: OI build-up 09:15-10:30 does not predict direction (49-55% right, option trades lose); 09:45 balance to 12:00 64% in 2026 only.
- `s7-expiry-days-2026.md` — S7 on all 50 expiry days of 2026 with exact NIFTY candles: -2.98 lakh, 3 of 12 months up; December was its best month.
- `intraday-timing-2026-12-20.md` — new strategy level 1: NIFTY moves most 09:15-10:30; a 5-minute push predicts nothing (50%); no time window where a quick option buy works on price alone.
- `s12-second-signal-2026-12-19.md` — S12 with "skip the first signal, take a same-side second one, +8% / -10%": Nov +7,074, Dec -14,023, both -6,949 (14 trades); with +10% / -5%: -1,050. Every signal + 4% stop: Nov-Dec 2026 +68k but 2025 -4.41 lakh (0 of 12 months), 2026 -2.94 lakh (3 of 12). Small target/stop grid 1-5% on 2026: no pair positive for S12 or S15.
- `nifty-year-chart.md` — NIFTY chart with the whole year (19 Dec 2026): where the data comes from, how exact it is, how it stays up to date.
- `day-replay.md` — the Replay tab (19 Dec 2026): a recorded day plays again, the user trades its signals on a simulated exchange; how it is built and how accurate it is.
- `live-trading.md` — real Dhan orders for S1 V2: design, safety rules, settings, tests, open risks, go-live path. Built 2026-12-05, off by default, never run against Dhan.
- `server-gcp.md` — backend runs on a personal Google Cloud VM (Mumbai) since 2026-12-06: setup, remote.sh/server.sh, schedule, token renewal caveat, how a running backend takes a new token (built 24 Dec 2026).
- `bugfix-plan-2026-11.md` — Approved Nov 2026 bug-fix plan (B1–B6, F1–F5) with per-item status and backlog.

## Maintenance log

| Date | Change |
|------|--------|
| 2026-12-27 | `gift-direction-2026-12-27.md`: GIFT Nifty direction gate on 17 strategies, 2025 + 2026: 0 pass; GIFT Nifty history downloaded (2024-2026) |
| 2026-12-26 | `s18-expiry-pullback-2026-12-26.md`: S18 committed, pushed and deployed (backend 9dccfb1, website ca2054e); first trading day 28 Dec |
| 2026-12-26 | `s18-expiry-pullback-2026-12-26.md`: S18 Near-Expiry Pullback built as a paper strategy and run through the real engine (264 trades, +14.10 lakh, study +15.00); not committed or deployed |
| 2026-11-29 | Initial memory repo seeded from DhanAlgoBackendV2 + DhanAlgoV2 @ main (Jul 2026 S6 release). |
| 2026-11-29 | Added `bugfix-plan-2026-11.md` (approved fix plan) and the Plans rule in `00-ai-instructions.md`. |
| 2026-11-30 | Follow-up batch X1 (instrument auto-refresh) + X2 (S1–S4 tests) recorded in the bug-fix plan; instrument/lifecycle/runbook notes updated. |
| 2026-11-30 | Added `session-2026-11-30.md` (first live session analysis). |
| 2026-12-01 | Added `session-2026-12-01.md`; runbook start command appends a per-day log, checks for a running instance, adds a liveness check. |
| 2026-11-30 | Runbook: market-session start/verify/stop, token check, timing, sleep and data-gap limitations. |
| 2026-11-30 | X6: CE red / PE green app-wide (user decision). |
| 2026-11-30 | X5: S1–S4 `rules` in strategy detail; explainer text config-driven. |
| 2026-11-30 | X3 (frontend cleanup, ESLint) + X4 (S6 thresholds from config, backend leftovers) recorded; API contract/S6/frontend-map/conventions updated. |
| 2026-12-01 | Added `travel-lid-closed-runbook.md` (pmset + hotspot travel session); linked from dev-runbook. |
| 2026-12-02 | Added `daily-market-routine.md` (backend.sh daily checklist); AGENTS.md: no agent start for live backend. |
| 2026-12-02 | Overnight charger note: display off + prevent sleep on AC for 09:05 schedule. |
| 2026-12-16 | Added `r-strategies-2026-12-16.md`: six new rules from 2025, tested once on 2026; none passed, R1 (expiry eve) is the near miss |
| 2026-12-16 | Added `s8-v2-test-2026-12-16.md`: weak-signal lockout for S8, tested on our recordings; small unproven gain, not built |
| 2026-12-17 | Added `session-2026-12-16.md` (live +4,601, paper −39,661) and `reports/report-2026-12-16.md`; R1/R3 2022–2024 test: not passed |
| 2026-12-17 | Added `scalping-study-2026-12-17.md` (short stop/short target: no version works) and the correction in `r-strategies-2026-12-16.md` |
| 2026-12-17 | Added `stop-target-limits-2026-12-17.md`: fixed stop/target on this week's and the last 10 days' trades; 5%/10% hurts 18 of 19 strategies, no pair helps |
| 2026-12-17 | Added `s8-calm-exit-test-2026-12-17.md`: calmer wall exit for S8 on recorded days; no proven gain |
- `monthly-expiry-2026-12-27.md` — NIFTY monthly expiries against weekly ones, 2022-2026: no proven profit; E1's selling rule is weaker on monthly expiries (+4,046, t 1.2, against +7,094); the monthly contract held for 2-4 weeks: 51 trades tried, best t 1.01, no profit either.
- `gift-direction-2026-12-27.md` — signals only in GIFT Nifty's overnight direction (2025 + 2026, 17 strategies, real engine): no strategy passes; NIFTY goes on the same way on only 53% of days; Dhan has GIFT Nifty 1-minute history (security 5024), with a contract roll-over jump each month.
- `s12-backtest-2026-12-27.md` — S12 as built on exact data: 2025 -3.43 lakh, 2026 to 24 Dec -3.54 lakh, 4 of 24 months up; our own recordings 1-24 Dec +87,996 (15 trades); loses under every fill assumption; stays paper.
- `s12-recorded-days-2026-12-17.md` — S12 Snap Back on all 13 recorded days: +87,314 net, 12 trades, 7 won; 3 new-day trades all won; two-year test still says it loses; stays paper.
| 2026-12-24 | `b-strategies-2026-12-24.md`: B1-B9 as built on 2025 and 2026: 2025 -35.69 lakh (all nine lose), 2026 -16.64 lakh (4 of 12 months up); no edge, paper only |
| 2026-12-24 | `b-strategies-2026-12-24.md`: B1-B9 Bollinger Bands paper strategies + their own page built and tested (branch `bollinger-b-strategies`, not committed or deployed); recorded days: 97 trades, -2.29 lakh |
| 2026-12-24 | `bollinger-finder-2026-12.md`: strategy finder built; Bollinger Bands on 2025 (2,884 combinations) then 2026: 0 pass, 2 watch, 3 fail; best 2025 rule t 2.13 against a luck bar of 3.10; nothing built |
| 2026-12-24 | `bollinger-finder-plan-2026-12.md`: approved plan for a strategy finder (Bollinger Bands first): find on 2025, check on 2026, luck check, build nothing if nothing passes |
| 2026-12-22 | `pdh-pdl-recorded-days-2026-12-22.md`: built as paper strategies A1-A6 (reverse wall rule, six exits) at the user's request; not committed or deployed yet |
| 2026-12-22 | `pdh-pdl-recorded-days-2026-12-22.md`: trade the touch of yesterday's high/low, 13 touches 3-21 Dec: no edge alone; with OI wall the reverse rule (wall → break, no wall → bounce) +159k on recorded days but fails on history (2025 −89.6k); a side-free wall definition loses everywhere; closed, no edge |
| 2026-12-21 | `vol-scenarios-2026-12-21.md`: 630 volatility/option-chain scenarios chosen on 2022-24, tested 2025-26: expiry-day short straddle with leg stops holds in all 5 years; skew direction second lead; paper only |
| 2026-12-21 | `s8-conditions-search-2026-12-21.md`: 15 conditions and 629 pairs on S8 2025+2026: nothing positive in both years beyond chance |
| 2026-12-21 | `cross-rule-recorded-days-2026-12-21.md`: the cross-10:00-14:30 rule on our recorded Dec days: S8 15 trades +45.7k (all 49: +67.9k), S12 0 trades (all 14: +77.7k) |
| 2026-12-21 | `trend-filter-s8-s12-2026-12-21.md`: S8/S12 only when EMA20/50 and EMA50/SMA200 agree with the signal (2026): S8 loss halved but still −973/trade, S12 never passes |
| 2026-12-21 | `day-replay.md`: buy a signal's option again any time that day ("YOU" desk); built and tested, not committed or deployed |
| 2026-12-21 | `day-replay.md`: several strategies in one replay, side by side (one broker each); built, tested, committed and deployed 21 Dec |
| 2026-12-20 | `nifty50-tab.md`: NIFTY 50 tab (12 months, indicators, 8 signal rules with analysis, drawing tools) built, committed and deployed 20 Dec (with the 18-19 Dec work) |
| 2026-12-19 | `day-replay.md`: Replay tab built and tested, not yet committed or deployed |
| 2026-12-29 | `live-trading.md`: S7_EXPIRY_SCALP is the live strategy (5 lots, algo buys and sells on 29 Dec only), S8 paper only; deployed 29 Dec 02:47 |
| 2026-12-18 | `live-trading.md`: rule 11, BUY signals wait for the user; both switches start on the user every day |
| 2026-12-17 | `live-trading.md`: rule 9, USER MODE (one sell switch for the day), live trade section, Mac sounds |
| 2026-12-27 | Crypto work moved out of this repo into its own repo `crypto-paper-trader` (user rule: DhanAlgo and crypto are separate repos, managed separately; same server). Backtest did not pass (luck test 12.4%); 16-rule mix paper trader deployed on the server as `crypto-paper.timer`, day 1 = 27 Dec 2026 |
| 2026-12-27 | `avwap-finder-2026-12.md`: AVWAP (weighted by option volume) in the strategy finder, 9,358 combinations on 2025 then 2026: 0 pass, 2 watch, 3 fail; best 2025 rule t 3.29 against a luck bar of 3.30; nothing built |
| 2026-12-27 | `avwap-strategies-2026-12-27.md`: AV1-AV5 committed, pushed and deployed (backend b9dac9d, website afeb576); first trading day 28 Dec |
| 2026-12-27 | `avwap-strategies-2026-12-27.md`: AV1-AV5 AVWAP paper strategies + their own page built and tested (not committed or deployed); as built 2025 +16.44 lakh (the year they were chosen on), 2026 -2.78 lakh; no week line on 28-29 Dec |
- `playbook-study-2026-12-26.md` — 26 Dec 2026: rules from many market facts (gap, trends, drift, OI walls, IV skew, Sensex, Bank Nifty, VIX). 2026 alone: nothing beats luck. Five years: three rules hold every year (day-before-expiry sell at 12:00; boxed-in sell at 10:30; IV skew direction buy at 12:00). Built as paper strategies P1-P3 (playbook.py, cfg.PLAYBOOK).
- `level-variants-2026-12-26.md` — 26 Dec 2026: A4 V6 paper check 16-24 Dec (23 Dec trade not real: wrong level + no exit) and 76 versions with other highs/lows (yesterday's windows, 2-5 days, today's opening range). Nothing passed; nothing built.
