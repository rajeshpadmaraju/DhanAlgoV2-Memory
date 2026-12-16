# Two-year retest: no existing strategy makes money (16 Dec 2026)

Data: Dhan 1-minute option history, 482 days, 1 Jan 2025 - 15 Dec 2026 (data/server/history on the Mac, `data/history/nifty_1m` on the server; 2025-01-28 missing). Real engine, rules as built, 650 quantity, day stop ₹1,000/lot. Code and outputs: research/history (hist.py, retest.py, report.py, fair.py, checks.py, results_*.txt).

Jan 2025 - Nov 2026 (before the days the rules were tuned on), net per trade / total:
S8 −1,319 / −1.80M (1,367 trades, t −4.2, all 8 quarters negative) · S15 −1,041 / −1.23M · S16 −542 / −0.52M (t −1.2) · S17 −1,452 / −1.70M · V2 −1,368 / −1.62M · V3 −1,298 / −1.53M · V4 −1,025 / −0.79M · S7 −1,034 / −0.58M · S10 −548 / −0.62M (2025 −650k, 2026 to Nov +34k; t −1.6) · S9 −524 / −0.34M · all others negative too. Only December 2026 is good, the days they were chosen on. Random buys with S10's hours and exits: −1,200 to −1,700 per trade, so most strategies are no better than random buying.

How far to trust it:
- Two errors of mine were found and fixed on the way: (1) the half-minute snapshot used the next minute's closing NIFTY (look-ahead: made S7/S10 look like +1.1M winners); (2) stops filled at the minute's low. Keep both in mind for any new test on this data.
- Nine days that we also recorded: 201 identical trades average +2,010 in the history and +2,401 in the recording, so the test is about ₹400 per trade harsh, far less than S8's −1,319. About a third of the trades differ because a one-minute clock shifts entries.
- Until April 2026 the history's OI changes only every 3rd minute (every minute from June 2026), so fades are judged best on Jun-Nov 2026: S8 fades 339 trades −1,560 each (t −4.5), S17 626 trades −537 (t −2.0), S16 146 trades −917.
- PCR uses ATM±10 strikes instead of ±12; no real bid/ask (0.12% half spread assumed, plus the engine's 0.5% buy slippage).
Consistent with live: the 33 trades the algo handled alone, 7-15 Dec, lost 47.7k.

Recommendation to the user: stop live trading (paper only) until something passes: found on 2025, confirmed once on 2026.

## Correction, 16 Dec 10:35: check against the server's logged paper trades
- **Replay of our own recordings = paper, exactly.** 11, 14, 15 Dec (only strategies that ran today's rules that day): all 130 logged trades reproduced, same prices, exit reasons and P&L. One extra S8 replay trade (11 Dec 11:01, −2,374), cause not checked. (research/history/paper_match.py)
- **The 1-minute history test only roughly matches.** Same three days: 95 of 130 trades found (same strike and side within 3 minutes); −687 per trade against paper's −196.
- **The "₹400 per trade harsh" figure above was too low**: it covered only matched trades. Over ALL trades on the 9 recorded days the history is lower by: S8 874, S15 1,324, S16 1,991, S17 1,895, V2 307, V3 1,039, V4 1,876, S10 1,033 per trade (gap_all_trades.py). Few days, wide error, and they are the days the rules were tuned on, which flatters the recording, so it is not a pure test bias.
- So: S8, S1, V2, V5 still lose after taking the full gap off; S15, S16, S17, V3 (close), V4, S7, S9, S10 are NOT settled by the two-year test. The comparison with random buying used the same test, so it is not affected by a uniform gap.

## Why paper and the 1-minute backtest differ (16 Dec, after the user asked) - replaces the "take the gap off" reading above
- 15 Dec trade by trade (one_day.py, results_one_day.txt): 69 paper, 72 backtest, 50 the same; paper −19,491, backtest −47,144.
- Prices at the minute's end equal our own ticks exactly (median difference 0.00%), OI the same. The weak point is the half-minute check: it uses a price about 30 s old (median difference 1.2% on 11 Dec, 3.6% on expiry 15 Dec).
- **Clock test (clock_shift.py): our own recording and ticks, same engine, the 30 s check moved 10-25 s later: average per trade drops from +1,874 to +745...+907; the 1-minute history gives +733.** Only ~80% of the trades stay the same. So most of the gap is the December results depending on the exact seconds (rules tuned on those days at that clock), not a harsh backtest. Caveat: in the shifted runs OI is older by the shift.
- Per strategy, 9 days, recorded → range at +10..+25 s → history (thousand ₹): S8 105 → 11..34 → 76; S15 133 → 30..65 → 91; S16 113 → 29..75 → 64; S17 148 → 62..119 → 32.
- The one-check-a-minute thinning of our recording in results_one_day.txt is NOT usable (several strategies need 30 s snapshots and took no trades).
