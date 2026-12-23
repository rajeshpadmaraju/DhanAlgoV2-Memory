# S7 Expiry Scalp on all 50 expiry days of 2026 (23 Dec 2026): LOSES

User asked month by month. `research/s7_expiry_2026-12-23/` (`s7_2026.py`, `results_2026.txt`, `check.py`, `results_check.txt`). Real engine code, 10 lots, 09:45-12:30, S7's day stop 2,000 per lot, after charges. NIFTY = Dhan's exact 1-minute candles (user rule: real data only), options = Dhan's 1-minute history; bid/ask not in it (0.12% a side assumed + the paper model's 0.5%).

- 264 trades, 95 won (36%), net **-2,97,915**; 20 of 50 days up; 2 clearly good months (Sep +49,825, Dec 1/8/15 +65,339), Jan +4,561, nine losing. Per day -5,958, t = -2.59. Largest fall from a high -3,90,454.
- Average win +6,561, average loss -5,451. Exits: 10-minute time exit 160 trades +3,70,138; 20% stop 66 trades -5,90,970; trailing stop 38 trades -77,083.
- Without any spread, slippage or charges still about -1,53,000.
- S7's rules were chosen in December 2026, its best month: January to November is the unseen part, -3,63,254.
- Fairness: 15 Dec the same 5 trades as the real paper run (+22,184 against +26,510); 8 Dec +23,520 against +52,482 recorded, +19k to +50k when the 30-second check moves by seconds; 1 Dec +19,635 against +33,969 (recording started 10:41).
- 22 Dec (paper, from 11:26) +24,919 is not in the test: the option history ends 15 Dec.
- S7 cannot trade before 09:45 (setting), whatever the lookback.

## Other stops (user asked for 10%, 23 Dec)
`stops.py`, `results_stops.txt`. Same days and rules, only the premium stop changed: 5% -4,07,971 | **10% -3,46,845** | 15% -2,41,213 | 20% (as built) -2,97,915 | 25% -3,19,010 | 30% -3,15,751. None profitable.
- 10%: 288 trades, 84 won, 2 of 12 months up. 152 stops (-7,60,099) against 66 at 20%. 17 trades that won +96,116 with the 20% stop were sold for -85,301.
- S7 checks its stop every 30 seconds, so the 10% stop really sold at -14.0% on average (worst -25.6%).
