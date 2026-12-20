# The EMA50/SMA200 cross rule on our own recorded December days (21 Dec 2026)

Asked by the user: backtest the rule on "my captured data of Dec 2026", day-wise and trade-wise. Rule: the
EMA50/SMA200 cross on 1-minute NIFTY happened TODAY between 10:00 and 14:30, before the strategy's signal, on the
signal's side (CE after an up-cross, PE after a down-cross); else no trade. `research/cross_rule_recorded_days_2026-12-21/`
(run.py, results.txt with the full trade and day tables, the server's trade files).

Trades: 3-10 Dec (S8) and 3-14 Dec (S12) = the real engine on our recordings (limits10.pkl run; identical to the
server's paper on 11, 15, 16 Dec); S8 from 11 Dec and S12 from 15 Dec = the server's own paper trades. 14 Dec paper had
the ₹1,500/lot day stop (3 S8 trades; today's rule would stop after 1). 1-2 Dec left out (recording from ~10:45).
10 lots = 650 qty, after charges. 12 days.

| | trades | won | net | per trade |
|---|---|---|---|---|
| S8, all | 49 | 27 | +67,865 | +1,385 |
| S8, the rule takes | 15 | 10 | +45,728 | +3,049 |
| S8, skipped (22 cross against, 12 no cross today) | 34 | 17 | +22,136 | +651 |
| S12, all | 14 | 7 | +77,739 | +5,553 |
| S12, the rule takes | 0 | | | |

- On these days the rule doubles S8's result per trade but gives up a third of the total (fewer trades).
- S12: every one of its 14 signals was against the cross (it fades moves), so the rule removes all of S12's December profit.
- But: December is the month the rules were tuned on, 15 trades is a small sample, and the same rule on the 1-minute
  history made S8 worse in 2025 (−2,827 per trade) and only −672 in 2026 (see trend-filter-s8-s12-2026-12-21.md).
  Not enough to make it a live rule.
