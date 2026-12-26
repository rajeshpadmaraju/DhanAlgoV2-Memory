---
name: october-pattern-2026-12-26
description: Why S11 made 73k on 19 and 26 Oct 2026; the swing-reversal pattern fails on 2022-2026; lead found - near-expiry pullback held to 15:10 (paper candidate, not built)
metadata:
  type: research
---

# The October pattern (26 Dec 2026)

User: find what happened on 19 and 26 October (S11 +35,726 and +37,449), then build a strategy that triggers on the same pattern, at any time of day.
Scripts: `research/october_pattern_2026-12-26` (swing.py, swing_rep2.py, near.py, near_rep.py, luck.py, risk.py; run in that order with the backend's .venv, seconds each). 10 lots, after charges and 0.5% slippage a side, 1-minute Dhan history, 1,200 days Jan 2022 - Nov 2026.

## The two days
- 19 Oct (Mon, **expiry day**: 20 Oct was a holiday): 5 days +2.8% before it, then -257 to 22,889. News: private banks fell after weekend results, Brent 107-109, foreign selling.
- 26 Oct (Mon, day before expiry): 4 falling days before it (-1.7% in 5 days), low 22,387 at 09:26, then +153 to 22,753. News: value buying, metals and pharma; crude had hit 114 on the 23rd.
- Shared: a turn against the 5-day swing, a first two hours wider than usual (1.2x and 1.65x), a pullback to the day's average, 0-1 days to expiry.

## Swing reversal (5-day move 1.5%+, today the other way): FAILS
36 versions (two entry modes, three exits, six filters): 15 positive, best t 0.98. After 11:15 NIFTY kept the day's direction on 53% of these days, +1 point on average.

## Lead: near-expiry pullback (NOT the pattern asked for; found while testing it)
Rule: expiry day or the day before; every 15 minutes from 10:15 the direction is read (0.2% from the open and on the same side of the session average); when NIFTY is back within 0.035% of the average and has turned over 2 minutes, buy the ATM option in that direction; 30% stop; hold to 15:10; no buy after 14:00 (13:00 on expiry day).
- 265 trades, 32% won, **+15.0 lakh**, t 2.55, without best 5 days +7.2, without best 10 +2.0. Average win 44,971, average loss 12,586, median trade -8,044, worst -38,328.
- By year (thousand): 2022 +683, 2023 +120, 2024 +419, **2025 -200**, 2026 +478 (Apr-Jul 2026 all negative). 36 of 59 months up. Deepest fall 3.58 lakh, 11 losses in a row.
- 17 variations of one setting, timing or cost: all positive; +1% extra cost a side still +12.5. Controls: opposite side -4.8, no pullback -1.8, random side -1.1.
- Luck check (signals on another day's prices, same days to expiry, all 60 combinations looked at): 95% bar 2.03, 0 of 200 runs reached 2.55.
- **Weak points:** since expiry moved to Tuesday (Sep 2025) +4.0 lakh, t 1.21, and -1.8 without the best 5 days. December 2026 (not used in the search): 4 trades, -7,245. Not run through the real engine yet; matched S11 trades are about 370 a trade worse in the engine.
- The two October days are left out of every number above; the rule would have made +111,424 and +40,006 on them.

Status: built on 26 Dec 2026 as S18_EXPIRY_PULLBACK (paper only), and run through the real engine: 264 trades, +14.10 lakh, t 2.44 (this study: 265, +15.00). See `s18-expiry-pullback-2026-12-26.md`.
