---
name: monthly-expiry-2026-12-27
description: NIFTY monthly expiries against weekly ones, 59 monthly and 200 weekly expiries 2022-2026 - no proven profit, selling is weaker on monthly expiries
metadata:
  type: strategy
  status: checked 27 Dec 2026, nothing built
---

# NIFTY monthly expiries: do they make profits? (27 Dec 2026)

The user asked: "Can we take Monthly Nifty50 expiries, is it make profits?" Code and results: `research/monthly_expiry_2026-12-27/`
(monthly.py, ours.py, results_*.txt; both run in seconds on the data already on the Mac).
1-minute option history Jan 2022 - 22 Dec 2026, 10 lots (650), all charges, 0.5% slippage a fill. Monthly = last expiry of its month.

**Answer: no proven profit.** None of the 25 simple trades reaches t 2 on monthly expiries (best +1.2).

| Trade, per expiry | Monthly (59) | Weekly (200) |
|--|--|--|
| Expiry day, sell ATM call+put, 25% stop each, 09:21-15:10 (E1) | +4,046, t 1.2; 2026 -84k | +7,094, t 3.7 |
| Same without stops | -6,840, worst -184k | +2,159, worst -268k |
| Expiry day, buy ATM call+put | +4,600, t 0.6; 2025 -298k, 2026 -22k | -4,209 |
| Expiry day, buy ATM call / put | -4,505 / +9,105 (t 1.1) | -4,437 / +228 |
| Held 1-4 days to expiry, buy ATM call+put | -15.7k to +21.9k, t under 1 | all negative |
| Held 1-4 days to expiry, sell ATM call+put, no stop | -27.4k to +11.2k, worst -425k | +5.7k to +23.8k, worst -475k |

Our strategies (saved backtests, all days of the week that ends in the monthly expiry):
- S8 2022-2026: -737 a trade (685 trades) against -914 in weekly weeks. Loses in both.
- S12 2025-26: -3,805 a trade against -1,224: clearly worse in monthly weeks.
- S18's rule 2022-2026: +6,290 (59 trades, t 1.4) against +5,376 (212, t 2.2): no real difference.
- S1-S17 on 2025-26: only S1_FADE_V4 (+237, t 0.2) and S4 (+2,046, 23 trades, t 1.0) are above zero in monthly weeks; both are noise.

**Not tested:** the monthly contract bought or sold EARLIER than its last week (e.g. 2-4 weeks before expiry). The download holds
only the nearest expiry. It needs expiryFlag MONTH from Dhan's rollingoption API and a valid token (the Mac's expired 5 Dec 2026).
No recorded day is a monthly expiry yet; the first one is Tue 29 Dec 2026.
