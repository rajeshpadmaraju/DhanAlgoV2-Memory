---
name: strategies
description: Paper strategy registry S1–S8 and engine (S8 = context-aware picker; day stop of ₹1,000 per lot on every strategy, ₹2,000 on the S7 expiry scalp)
---

# Strategies (paper trading)

**Source of truth:** `app/modules/strategies/config.py` (`STRATEGY_REGISTRY`) + `engine.py` + `service.py`.

> **Paper only** — no Dhan order API in strategy module.

## Registry IDs

| ID | Name | Kind |
|----|------|------|
| `S1_FADE` | OI Wall Fade | Mean reversion |
| `S2_BREAKOUT` | OI Wall Breakout | Momentum |
| `S3_PCR_SCALP` | PCR Shift Scalp | Momentum |
| `S4_OI_BUILDUP` | OI Buildup Alert Scalp | Momentum |
| `S6_IC_STRANGLE` | Adaptive Short Iron Condor | Option selling |
| `S1_FADE_V3` | OI Wall Fade v3 = v2 entries + bounce exit (paper only, experiment of S1_FADE, compared with V2; built 2026-12-10) | Mean reversion |
| `S1_FADE_V4` | OI Wall Fade v4 = v2 setup + exits, two extra ENTRY rules (paper only, experiment of S1_FADE, compared with V2; built 2026-12-10) | Mean reversion |
| `S1_FADE_V5` | OI Wall Fade v5 = v2 setup + ONE limit target at +4.9% for the whole position (paper only, experiment of S1_FADE, compared with V2; built 2026-12-10) | Mean reversion |
| `S7_EXPIRY_SCALP` | Expiry Momentum Scalp (expiry days only; built 2026-12-08; LIVE from 29 Dec 2026, 5 lots, user decision) | Momentum |
| `S8_ADAPTIVE` | Adaptive Picker: reads the market context, picks a playbook or stands aside (its own strategy; built 2026-12-10; live 11-28 Dec, paper only from 29 Dec 2026) | Context-aware |

## Shared parameters (`StrategyParams`)

Lot size, daily loss cap, max trades/day, IST time window, slippage, T1/T2 profit multiples, stop % — per-strategy overrides in `config.py`.

**Paper-testing mode (user decision 2026-12-02); restore before production.** Local backend `.env`:
- `ENFORCE_STRATEGY_LIMITS=false`: no `max_trades_per_day`, no per-strategy daily loss limit, no combined ₹50,000 halt (`engine._can_enter`; S6 `check_s6_entry_signal`). Default `true`.
- `TRADE_LOTS_OVERRIDE=10`: every strategy (S1–S4 and S6) trades 10 lots = 650 qty; `cfg.lots_for(params)`. Default `0` = per-strategy `trade_lots` (S1–S4 2, S6 1). The T1 partial exit still takes `quantity // 2` (5 lots).
- **Still enforced (user: "one open trade at a time is fine"):** `max_open` = 1 per strategy.
- Config values (set by the user on 2026-12-05): every strategy (S1, S1 V2, S2, S3, S4, S6) 20 trades/day and a ₹20,000 daily loss limit; combined ₹50,000 across the real strategies (S1 V2 excluded). Before that: caps S1 3 / S2 2 / S3 4 / S4 5 / S6 2; loss limits S1/S2 ₹4,000, S3 ₹3,000, S4 ₹2,500, S6 ₹5,000; combined ₹18,500. `tests/conftest.py` pins production behaviour, so tests don't depend on `.env`.
- **Before production: set `ENFORCE_STRATEGY_LIMITS=true` and `TRADE_LOTS_OVERRIDE=0` (or the chosen size).**

## Runtime

- Started in `main.py` lifespan: `strategy_service.start()`.
- Engine evaluates on live snapshots/candles from market + option chain path.
- State/history: `modules/strategies/store.py` + models in `models.py`.
- Redis keys:
  - `strat:open` — open trades.
  - `strat:pending` — pending signals.
  - `strat:peak:{date}` — peak OI per strike.
  - `strat:trades` — closed trades, capped.
  - `strat:signals:{date}:{strategy}` — **per strategy** since 2026-11-29, so S6's per-tick logging can't crowd out the others.
  - `strat:history:{date}` — engine snapshots, capped at `HISTORY_MAX` = 90, reloaded in `ensure_loaded`, so OI series survive restarts.
  - `strat:pcr|vix|straddle:{date}`.
- Lot size at entry comes from the instrument master for the traded contract (`lot_size_for_security_id`). `StrategyParams.lot_size` (65) is only the fallback. NIFTY = 65.
- Strike step is inferred from the snapshot (`indicators.strike_step`, fallback 50). No hardcoded 50 in S4/S6.
- Closed trades are loaded once per tick (`engine._closed_cache`) for entry guards.
- Trades whose `entry_time` date ≠ today close on the next tick with `session_carryover_exit` at their **last mark**, because today's snapshot may be a different expiry.
- REST: `modules/strategies/router.py` — list, detail, S6 payoff.

## Tests

`tests/test_s6_*.py` — regime, credit, strikes, integration.
`tests/test_option_chain_cache.py`, `tests/test_bugfix_regressions.py` — regression tests for the 2026-11 fixes (cache slicing, history round-trip, per-strategy signals, S6 qty P&L, VIX parse, carryover exit, strike step). `tests/test_strategies_s1_s4.py` — characterisation tests for S1–S4 entries, guards and exit ladders (added 2026-11-30). If a strategy change is intended, update these expectations deliberately.

## UI thresholds

`StrategyService._rules` mirrors the engine's exit ladders from config into `StrategyDetail.rules`. If you change an exit ladder in `engine.py`, update `_rules` and `tests/test_strategy_rules.py` too.

## Frontend

`/strategies` list from `GET /api/v1/strategies`; detail page uses strategy id in URL.

Deep dive for S6: `s6-iron-condor-strangle.md`.

## S1 re-entry pause (user-approved 2026-12-02)

`cfg.S1_REENTRY_COOLDOWN_MIN = 15`: after an S1 trade closes, no new S1 entry for 15 minutes (`engine._in_reentry_cooldown`, checked in `_can_enter` after `max_open`, before the limits switch, so it **applies in paper-testing mode too**). It reads the latest `exit_time` in `_closed_cache`, which also holds a trade closed earlier in the same tick, so "exit and re-enter on the same tick" is blocked. 0 disables it. `tests/conftest.py` sets it to 0 for the characterisation tests; `test_s1_reentry_pause` covers it.

Why: live on 30 Nov and 1 Dec, S1 exited on the first OI dip and re-entered the same setup at once. Replay sweep on 1 Dec (10:41–12:17 only, S1 only):

| Pause (min) | Paper mode (no caps, 10 lots) | Live settings (caps, 2 lots) |
|---|---|---|
| 0 | 11 trades, −₹26,260 | 3, −₹844 |
| 5 | 6, −₹14,138 | 3, −₹455 |
| 10 | 5, −₹14,697 | 3, −₹10 |
| **15 (chosen)** | **3, +₹1,125** | **3, +₹225** |
| 20 | 3, +₹9,627 | 3, +₹1,925 |
| 30 | 3, −₹25,331 | 3, −₹5,066 |

Results are noisy: 20 beats 15 and 30 is worst, decided by which single trade lands (at 30 min, an 11:58 entry hit `sl_premium`). 15 was picked as the smallest pause that removed the churn, not the best number, to avoid overfitting 1.5 hours of data. **Re-run the sweep on full recorded days before changing it.**

## Live-tick exits (built 2026-12-02, user-approved; first live day 2 Dec)

Entries stay on the 30s option-chain snapshot. **S1–S4 price exits also run on every live feed tick of the held contract:** T1 partial, trailing stop and T2 for S1/S2; T1 partial (70%/60%), T2 runner and SL premium for S3/S4; SL premium for S1/S2.
- **Code:** the price block of each 30s ladder moved into `engine._price_exit` / `_scalp_price_exit`, which the 30s path calls in the same position (replays of 1 Dec are identical before and after). `PaperTrade.security_id` is the contract, set at entry; `_enter_trade` then calls `subscribe_hook` (set by `StrategyService` → `subscription_service.subscribe(..., mode="quote")`). `watch_open_trades()` re-subscribes after a restart. `StrategyService` registers a `tick_aggregator` tick callback → `engine.on_price_tick(sid, ltp)`. That call is a cheap filter; it queues one `_run_tick_exit` per contract and coalesces ticks to the latest price. `apply_tick_price` runs under `engine._lock`; `run_tick` holds the same lock around `process_snapshot` (not around the REST chain fetch). The exit fill is the tick LTP, `exit_time` is the wall clock, and the trade note says `Live-tick exit (reason) @ px`. The daily report marks these as "(live tick)" and counts them.
- **Unchanged and still 30s only:** wall-collapse / false-breakout / PCR-reversal / buildup-reversal (OI-based), SL spot, hold-time and session exits, all of S6.
- **Switch:** `TICK_EXITS_ENABLED` (default true; `.env` `TICK_EXITS_ENABLED=false` → 30s-only, as before).
- **Can't be verified by replay** (recordings are 30s). Verify on live days: report "(live tick)" exits, and compare the exit price with the stop level.
- Tests: `tests/test_tick_exits.py` (8). **120 tests passing.**

## S7 Expiry Momentum Scalp (built 2026-12-08, user-approved; expiry days only; LIVE since 29 Dec 2026)
- 29 Dec 2026: the user made it the live strategy (5 lots, algo buys and sells that day, S8 back to paper). It is now in `SUPPORTED_STRATEGIES`; rules unchanged; live day stop is the live one (₹1,000 per lot). Details: live-trading.md. The lines below about "paper only" describe 8-28 Dec.
- Day stop: ₹2,000 per lot (`S7_DAY_STOP_LOSS_PER_LOT`; user decision 2026-12-11: "for expiries keep 2000 per lot ... only for S7 expiry scalp"); ₹20,000 at 10 lots. Every other strategy has ₹1,000. Why: one 20% stop here is about ₹1,000 per lot, so the common stop ended S7's day after its first loser. Test and data caveat: profit-target-study-2026-12-10.md.
- User instruction 2026-12-08: "strictly it is paper only for now just like other strategies" and "should paper trade only on expiry days". Do not make it live or run it on other days without the user asking.
- Code: `app/modules/strategies/s7_expiry_scalp.py` (`detect`, `evaluate_exit`, `breakout`); settings `S7_*` in `strategies/config.py`; engine hooks `_detect_s7`, dispatch in `_evaluate_exits`, `_price_exit` returns None for S7. Tests `tests/test_s7_expiry_scalp.py` (20).
- Rule: only when `snap.expiry == today`; 09:45–12:30 (no entry after 12:30: user rule added 2026-12-08 evening, `S7_PARAMS.end_minute`; the research set ran to 14:30; an open trade still runs to its own exit); spot above every spot of the last 30 min → buy ATM CE, below → buy ATM PE (needs ≥ 70% of the 30-min window recorded; skips premium < ₹8). Exits on the 30s snapshot against the BID: 20% stop; 20% trail from the best price once 10% up; 10-min hold cap; 15:00. 10-min pause after an exit. One position at a time. No profit targets (`target1 = target2 = entry × 1.10` only marks where the trail starts). Live ticks update the price but never exit it (matches the backtest; a tick-level trail would behave differently and is untested).
- Lunch (12:00–12:30) is allowed (it does not use `_time_ok`).
- Paper-only guard: `S7_EXPIRY_SCALP` is not in `live/broker.py` `SUPPORTED_STRATEGIES`; a test proves no order is sent even with `LIVE_STRATEGY_ID=S7_EXPIRY_SCALP`.
- It is a real strategy (not an experiment copy): its P&L IS in the combined paper total.
- Engine replay with the 12:30 cutoff, 10 lots: 8 Dec 4 trades / 3 wins / net +52,482; 1 Dec unchanged (3 trades, +33,969). The cutoff was chosen after seeing 8 Dec's five losing afternoon trades, so the +52k is fitted to that one day, not a forecast.
- Engine replay before the cutoff (entries to 14:30), 10 lots: 8 Dec 9 trades / 3 wins / net +29,915 (research backtest +32,377; same 9 trades, the gap is the engine's entry/exit slippage); 1 Dec 3 trades / 1 win / +33,969 (one +50.6k trade; 96 min of data); 2, 3, 4, 7 Dec no trades. S1/V2/S3 replay results unchanged by the addition.
- Evidence is thin (one full expiry day). Next expiry: Tue 15 Dec 2026. Review after 2–3 expiry days before any talk of live.
- Frontend: signal labels `S7_BREAK_UP/DOWN`, exit explainer and "Trail starts" mark (`StrategyRules.expiry_day_only`, `trail_pct`, `trail_arm_pct`, `cooldown_minutes`, `lookback_minutes`).

## S1_FADE_V3: v2 + bounce exit (built 2026-12-10, user-requested; PAPER ONLY)
- User: "Build new strategy s1v3: copy s1 V2 logic ... so we can compare it ... make it only for paper". Do not make it live or fold it into V2 without the user asking. V2 (live, 20 lots) code and settings were not touched.
- Code: `app/modules/strategies/s1_fade_v3.py` (own copy of V2's detect / spot_stop / structural_exit_reason + `start_bounce_wait`, `bounce_outcome`); settings `S1V3_*` in config.py (entry values are assigned FROM the V2 constants so entries stay identical); registry `experiment_of="S1_FADE"`, new `StrategyInfo.compare_with="S1_FADE_V2"` (report prints "S1_FADE_V3 vs S1_FADE_V2 (same entries, different exit)"). Tests `tests/test_s1_v3.py` (20). Not in live `SUPPORTED_STRATEGIES`.
- Bounce exit (the only change): at the wall-collapse signal, if a market sale would be a loss AND LTP ≥ entry × (1 − `S1V3_BOUNCE_MAX_DOWN` 3%): no sale; `pending_exit_reason="wall_collapse_bounce_wait"`, limit = entry × 1.01 (`S1V3_BOUNCE_LIMIT_PCT`), stop = signal LTP × 0.95 (`S1V3_BOUNCE_STOP_PCT`), deadline 180 s (`S1V3_BOUNCE_WAIT_SEC`; 0 = V2 behaviour). Resolved on every tick and 30 s snapshot in `engine._resolve_pending_exit`: LTP ≥ limit + 0.05 (`S1V3_BOUNCE_THROUGH`) → `bounce_limit_exit` at the limit; LTP ≤ stop → `bounce_stop_exit` at market; deadline → `bounce_timeout_exit` at market. Winner, or more than 3% down → sells at once like V2.
- Re-entry pause counts from the SIGNAL (`PaperTrade.exit_signal_time`, used by `_in_reentry_cooldown`), not the later sale. Without it the first replay showed V3 −28k vs V2 only because delayed exits shifted/missed later entries (e.g. 3 Dec 13:32 winner missed); with it V3 takes exactly V2's entries on all 7 days.
- Replay 1-9 Dec, 10 lots, 30 s snapshots (no ticks in replay, so some fast bounces are missed): V2 +56,566 vs V3 +71,832 (**+15,265**): 01 0, 02 −1,940, 03 +3,192, 04 +7,889, 07 +402, 08 0, 09 +5,722. Tick study estimate on 37 trades: +20.7k (see exit-study-2026-12-09.md). Live engine resolves the wait on ticks.
- Review V3 vs V2 after 1-2 weeks of paper results before considering the change for V2.
- `.gitignore`: added `data/server/` (pull-data copies were blocking `remote.sh deploy` as uncommitted files; the 6-7 Dec files already tracked stay tracked).
- **V3 change 2 (2026-12-10, user: "yes add it to v3 as change 2"): sell winners higher.** At the wall-collapse signal, if a market sale would be a profit: `pending_exit_reason="wall_collapse_profit_wait"`, limit = signal LTP × 1.03 (`S1V3_PROFIT_LIMIT_PCT`), stop = signal LTP × 0.97 (`S1V3_PROFIT_STOP_PCT`), up to 180 s (`S1V3_PROFIT_WAIT_SEC`; 0 = change 2 off, change 1 unaffected and vice versa). Exit reasons `profit_limit_exit` / `profit_stop_exit` / `profit_timeout_exit` (change 1 keeps `bounce_*`), so the report shows each change's result. Same machinery as change 1 (`start_bounce_wait` handles both; `_OUTCOMES`), `exit_signal_time` set, so entries still equal V2's. Works on the remaining quantity after a T1 partial.
- Tick-level engine replay, 3/4/7/8/9 Dec, 10 lots (`research/exit_study_2026-12-09/v3c2_replay.py`): V2 +38,132 | V3 change 1 only +58,918 (+20,786) | V3 changes 1+2 **+90,110 (+51,978)**; per day vs V2: +13,273, +29,946, −4,340, +1,336, +11,762; same entries as V2 every day. By exit reason vs V2's exit of the same trade: profit_limit 13 trades +50.7k, profit_stop 6 trades −19.5k, bounce_limit 8 trades +23.7k, bounce_timeout 1 trade −2.9k. These are in-sample (the rules were chosen on these days): judge V3 on days from 10 Dec on. Tests now 26 in tests/test_s1_v3.py (317 backend tests).

## S1_FADE_V4: v2 + two entry rules (built 2026-12-10 after the −38.7k live day; PAPER ONLY)
- User asked for algorithm changes "to make more profits and cut losses and make a new strategy if required". V3 = new exits with V2's entries; V4 = new entries with V2's exits. Do not make it live or change V2 without the user asking.
- Code: `app/modules/strategies/s1_fade_v4.py` (own copy of V2's detect/spot_stop/structural exit + `entry_block`); settings `S1V4_*` (setup values assigned from V2's); registry `experiment_of="S1_FADE"`, `compare_with="S1_FADE_V2"`; engine hooks `_detect_s1v4`, sl_spot, structural exit; replay DETECTORS; tests `tests/test_s1_v4.py` (14). Not in live `SUPPORTED_STRATEGIES`.
- Rule 1 `S1V4_MIN_RANGE_POINTS=40` over `S1V4_RANGE_WINDOW_MIN=30`: no entry when NIFTY's 30-min high-low range is smaller (too little history also blocks). Rule 2 `S1V4_MAX_AGAINST_POINTS=20` over `S1V4_AGAINST_WINDOW_MIN=30`: no entry when NIFTY moved ≥ 20 pts against the trade (CE: fell; PE: rose) since the window began. 0 = rule off. A blocked setup ends that side's wall loop for the tick (same as the replay test) and is retried on the next snapshot.
- Replay 1-10 Dec, 10 lots: V2 52 trades +25,648 (worst day −30,918) vs V4 32 trades **+83,893** (worst day −5,829). In-sample (≈100 filter variants were tried on these 8 days); see session-2026-12-10.md for what was rejected.
- Report line wording changed to "X vs Y (the version it is a trial of)" for V3 and V4.

## Day stop: ₹1,000 per lot on every strategy, ₹2,000 on the S7 expiry scalp (user rule 2026-12-10, "this is the rule should be followed"; S7's amount: user decision 2026-12-11)
- `DAY_STOP_LOSS_PER_LOT=1000` (.env / `settings.day_stop_loss_per_lot`; 0 = off for every strategy, S7 included). S7 alone has its own amount: `S7_DAY_STOP_LOSS_PER_LOT = 2000` in `strategies/config.py` (a constant, not an .env setting; 0 = no day stop for S7). `cfg.day_stop_per_lot(strategy)` picks the amount; `cfg.day_stop_loss(strategy)` = that × `lots_for(params)` (₹10,000 at the server's 10 paper lots, ₹20,000 for S7). `cfg.day_pnl` / `cfg.day_stop_reached(trades, strategy, day)` are the one pure rule: `engine.day_stop_hit()` uses it on its per-tick cache to block `_can_enter` for the rest of the day, and the page stats use it on the trades the endpoint loaded (so the "Day stop reached" pill is right after a restart too). Measured on closed trades ENTERED that day, net of charges. Always on (not tied to `ENFORCE_STRATEGY_LIMITS`). Does not close an open trade, so a day can end well below the stop (seen: up to 1.9 times). Applies to S1_FADE too (the frozen logic is untouched; only its day ends earlier).
- Live uses the same number with `LIVE_LOTS` (live-trading.md).
- Tests `tests/test_day_stop.py` (30: S7's own amount, live ignores it, page stats, report wording, the live notice); `tests/test_strategy_pages.py` (14: both page endpoints for every strategy); `tests/conftest.py` switches the day stop off for the characterisation tests.
- Effect per strategy on 1-10 Dec: profit-target-study-2026-12-10.md. At ₹1,000 per lot it hurt V4 (−27.9k) and S7 (−44.1k). 11 Dec, user: S7 gets ₹2,000 per lot; on the two recorded expiry days that stop is never reached (S7 +86,451 as replayed, the same as no stop; data caveat in the study). V4 keeps ₹1,000. Do not exempt or change a strategy without the user saying so.
- Reports: the header of a replay and of the daily report names the amounts (`report.day_stop_setting`); the line "Day stop: X took no new trade after HH:MM" is worked out from the trades, and says "Day stop level ... but N trade(s) were entered after that" for a day traded without the rule.

## S1_FADE_V5: v2 + one 4.9% limit target (built 2026-12-10, user-requested; PAPER ONLY)
- Everything in profit-target-study-2026-12-10.md. One line: win rate 61% and half the worst day, but +14.9k against V2's +26.3k on the 8 days, because it cuts the few big winners; it helps on choppy days and costs on big-move days.
- Do not make it live or fold it into V2 without the user asking.

## Market context + S8_ADAPTIVE (built 2026-12-10, user-requested; PAPER ONLY)
- Everything in adaptive-picker-2026-12-10.md. `context.py` names the regime every 30 s (scorecard of six votes, thresholds scaled by a yardstick taken from the last 5 days); `s8_adaptive.py` picks: stand aside (dead / warm-up / expiry afternoon), QUIET fade with a 4.9% target, FADE on V2's exits, MOMENTUM on expiry mornings at half size; CE only / PE only in a one-way market.
- Backtest as built on 11 Dec (2-minute confirmation of a new regime, `CTX_CONFIRM_SNAPSHOTS = 4`): +86.2k on 28 trades, 71% wins, 7 up days / 1 down, but the down day is −19.1k from ONE fade (−23.7k), +48.9k of the total is 7 expiry-morning trades, part of that rests on a data gap (total between +67.6k and +86.2k), and everything is in-sample. Judge by playbook on paper.
- Context files on the server: `data/context/days.json`, `data/context/context-DATE.jsonl` (`CONTEXT_DIR`).


## S9-S14: the lab (15 Dec 2026, paper only)

Six new entries that do not use the wall fade, with one shared exit ladder. Rules, evidence and caveats: `new-strategies-2026-12-15.md`.

## S15_HYBRID: S8 Picks + V3 Exits (15 Dec 2026, paper only)

S8's reading picks the trade, V3's exits manage it, S8's expiry-morning momentum kept. Analysis of every V3 + S8 combination and the build notes: `v3-plus-s8-2026-12-15.md`.
