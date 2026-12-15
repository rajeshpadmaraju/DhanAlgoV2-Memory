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
