---
name: monthly-expiry-2026-12-27
description: NIFTY monthly expiries 2022-2026 (59) - no proven profit on expiry day, in the last week, or held for 2-4 weeks; selling is weaker than on weekly expiries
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

## The monthly contract held for 2-4 weeks (same day, after the user's yes)
hold_jobs.py, hold_jobs_far.py, hold_download.py (server), hold.py, hold_check.py; results_hold*.txt. 1,381 read-only calls to Dhan
(expiryFlag MONTH), about 17 minutes. In at 09:21, 20 / 15 / 10 trading days before each of the 59 expiries, nearest 100-strike;
out 3, 2 or 1 week before expiry (09:21) or on expiry day 15:10. 10 lots, all costs, no stop.

**Answer: no profit either.** 51 trades tried, best t 1.01; luck alone gives a best t of about 2.0 (3.0 in 1 of 20 tries).

| Held to expiry, average per expiry | 4 weeks | 3 weeks | 2 weeks | worst single one |
|--|--|--|--|--|
| Buy ATM call+put | -23,099 | +41,925 (t 1.0) | -17,278 | -607k |
| Buy ATM call | -17,917 | +13,637 | -28,663 | -388k |
| Buy ATM put | -5,182 | +28,288 | +11,385 | -404k |
| Buy with the 20-day trend | +2,574 | +3,656 | +11,159 | -404k |
| Sell ATM call+put | +11,797 | -52,351 | +9,506 | **-1,626k** |
| Sell ATM call+put, buy 400 away | -16,268 (51 expiries) | -20,299 (t -2.1) | +2,652 | -108k |

- Buying at 3 weeks without its best 3 expiries: -325k. Out before the last week: best is sell 4 weeks > 2 weeks, +26,665, t 1.0, worst -845k.
- Why: the price is fair. 4 weeks before expiry both options cost 3.31% of NIFTY and NIFTY then moved 3.20% on average; 2 weeks: 2.25% and 2.17%.
- Checks: monthly prices identical to our nearest-expiry history on 5 last-week days (760 of 760 minutes); one trade by hand; buy + sell = minus costs.
- Estimate: 91 of 350 early exits had a strike more than 500 points away, which Dhan does not serve; its price follows the curve of three real
  strikes (straight-line version gives the same picture; setting it to zero makes "sell 4 > 3 weeks" look good, t 3.2: not real). Exits on expiry day need no estimate.
- Not tested: stops while holding, calendar spreads. No reason to expect more from them; a stop does not work overnight on a gap.
- API facts: expiryCode 1 = nearest monthly, 2 = the next one; on a monthly expiry day the next contract is code 2. Code 2 often has no strikes beyond
  about 6 steps since Dec 2025. Dhan now refuses faster than about 1.4 calls a second.
