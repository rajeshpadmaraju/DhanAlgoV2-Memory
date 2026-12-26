---
name: s18-expiry-pullback-2026-12-26
description: S18_EXPIRY_PULLBACK (Near-Expiry Pullback), a paper-only strategy built 26 Dec 2026 from the October pattern study; rule, how it is built, real-engine results on 2022-2026 and December
metadata:
  type: strategy
  status: deployed 26 Dec 2026, paper only
---

# S18 Near-Expiry Pullback (paper only, built 26 Dec 2026)

The user asked (26 Dec 2026): "yes build it as paper only strategy", after the October pattern study
(`october-pattern-2026-12-26.md`) found this rule as a lead. Paper only; never live without the user deciding.

## The rule (values exactly as in the study, nothing tuned afterwards)
- **Days:** expiry day and the trading day before it (`S18_MAX_DAYS_TO_EXPIRY = 1`, NSE holidays skipped).
- **Direction:** read every 15 minutes from 10:15 and kept until the next read. Up = NIFTY at least 0.2% above the
  day's open AND above the day's average; down = the mirror image; otherwise none (no buy until the next read).
- **Buy:** NIFTY within 0.035% of the day's average (about 9 points) and turned the direction's way over 2 minutes:
  the ATM CE (up) or PE (down), never cheaper than 20. 10:15-14:00; not from 13:00 on expiry day.
- **Sale:** 30% under the buy price (30 s check against the bid, and live ticks), else 15:10. No target, no trailing
  stop, no NIFTY stop, no time cap.
- Shared rules: one position, 15-minute pause after an exit, day stop 1,000 a lot.
- Against S11 (Two-Hour Trend): only near expiry, re-read every 15 minutes (S11 reads once at 11:15), held to 15:10
  (S11: 30 minutes, 12% stop, 8% trail).

## How it is built
- `app/modules/strategies/s18_expiry_pullback.py` (own module; no existing strategy's logic changed).
  Config `S18_*` and `S18_PARAMS` in config.py; registry entry after P3 ("Near-Expiry Pullback", "Expiry Pullback");
  engine: `_detect_s18` (last detector), exit dispatch, tick stop, no NIFTY stop; replay `DETECTORS`; service rule text.
- **The open is the open of NIFTY's 09:15 candle, not the first snapshot.** The first snapshot is 5-20 s late (45-55
  points off on 21 and 23 Dec, when 0.2% is about 50) or earlier than 09:15 with yesterday's close (24 Dec, 09:05).
  The average counts snapshots from 09:15 on only (the context's `session_mean` counts all). No 09:15 candle = no
  trade; when it is not among the 40 candles a check gets (start after about 12:35), the whole day is asked from the
  store (`engine._load_candles(limit)`, new optional argument; default 40 as before).
- A read needs 80% of the day's snapshots so far and one within 2 minutes of the reading time; a read that is not
  possible leaves no direction (the earlier one is dropped). After a restart everything is worked out again from the
  recorded day (`engine.lab_state[(id, date)]` holds a `DayState`).
- The strategy page shows the rule and "Today: <the newest read>" from `rules.exit_text`. Website: two signal labels
  in `src/components/strategies/StrategyUI.tsx` (S18_PULLBACK_UP / _DOWN). Not a seller: nothing in charges.ts.
- Tests: `tests/test_s18_expiry_pullback.py` (32). Whole suite 1,380 passed, 2 skipped. 16 deliberate breaks of the
  rule (no stop, any weekday, read sees the future, ...) each fail a test. Not in `SUPPORTED_STRATEGIES`.
- Every other strategy replays unchanged on the 18 recorded December days (1,279 trades identical before / after).

## Real engine, 1-minute history (research/october_pattern_2026-12-26/engine.py, engine_rep.py, results_engine.txt)
518 expiry days and days before, Jan 2022 - 21 Dec 2026, 10 lots (650), all charges, 0.5% slippage a side.
The two October days the rule came from (19 and 26 Oct 2026) and December 2026 are kept out of the totals.

| | trades | won | net | t | without best 5 days | without best 10 |
|--|--|--|--|--|--|--|
| Engine, as built | 264 | 30% | **+14.10 lakh** | 2.44 | +6.31 lakh | +1.09 lakh |
| Study (simulation) | 265 | 32% | +15.00 lakh | 2.57 | +7.21 lakh | +1.98 lakh |

- Same trades: 230 match (same day, side, within 2 minutes); on them the engine is 38 a trade worse. The rest differ
  because the engine checks twice a minute and the study once.
- By year (engine): 2022 +6.69 lakh, 2023 +0.98, 2024 +4.41, **2025 -2.20**, 2026 +4.21 (Jan-Nov).
- Expiry day +8.29 lakh (132 trades, 23% won, t 2.14); day before +5.81 (132 trades, 37% won, t 1.35).
- Average win 46,167, average loss 12,092, median trade -7,707. 174 of 264 end on the stop. Worst trade -38,296,
  11 losses in a row, deepest fall 3.54 lakh.
- **Weak points:** since Tuesday expiry (Sep 2025): 74 trades, +3.43 lakh, t 1.05, and -2.39 lakh without the best 5
  days. In every single year the total is negative without that year's best 10 days. The rule was found by looking
  at the same five years (the luck check in the study covers this only partly).
- December 2026 (not used in the search): history feed 5 trades, **-24,444** (1 Dec -11,208, 8 Dec -9,796, 14 Dec
  +9,866, 15 Dec -12,372, 21 Dec -934). On our own recordings with real ticks, 4 trades, **-7,861** (8 Dec -10,363,
  14 Dec +14,425, 15 Dec -12,672, 21 Dec +749): same entries within 25 seconds, so the history feed is a fair stand-in
  (it was the harsher of the two). 1 Dec and 22 Dec were not recorded from the morning.
- The two October days as built: 19 Oct +110,774 (PE 70.60 -> 241.59), 26 Oct +40,010.

## How to judge it
About one trade in three wins and a few big days make the year, so many paper days are needed: two trading days a
week, about one trade every second one of them. Do not tune the values on 2022-2026 again. Never live unasked.

## Status
- 26 Dec 2026: built and tested on the Mac.
- 26 Dec 2026 22:10 IST: committed, pushed and deployed after the user's yes (backend 9dccfb1, website ca2054e). Server tests
  1,379 passed, 3 skipped; backend restarted; 40 strategies on the page, S18 among them; live settings unchanged (S8,
  5 lots, day stop 5,000). Previous code: `data/backup/code-before-s18-2026-12-26.tgz`. First trading day Mon 28 Dec
  2026 (the day before expiry).
