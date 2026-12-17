# S12 Snap Back on all our own recorded days (1-17 Dec 2026)

Asked by the user 17 Dec evening ("backtest S12 with my live data since December, day-wise and each trade"). Real engine, 30 s snapshots + live ticks, 10 lots, today's rules, day stop ₹1,000 per lot, after charges. `research/s12_recorded_days_2026-12-17/` (`run.py`, `check.py`, results, the server's day context).

**12 trades, 7 won, 5 lost, net +87,314 (gross +90,526).** 13 recorded days, 7 with trades: 4 up, 3 down.

| Day | Trades | Net |
|---|---|---|
| 3 Dec | 3 | +46,648 |
| 4 Dec | 1 | −666 |
| 8 Dec | 3 | −5,846 |
| 11 Dec | 1 | −10,280 (day stop) |
| 14 Dec | 1 | +27,065 |
| 16 Dec | 1 | +10,130 (real server paper, replay identical) |
| 17 Dec | 2 | +20,264 (real server paper, replay identical) |

- No trade: 1 and 2 Dec (recording started 10:41 and 10:51; the rule needs the day from 09:30), 7, 9, 10, 15 Dec (no stretch of 2 units that stalled).
- Prices checked against the raw tick files, trade by trade: buys and sells are at or slightly worse than the ticks (paper adds 0.5%).
- New days only (15-17 Dec, after the rules were fixed): 3 trades, 3 won, +30,394. The rules were chosen on 1-14 Dec.
- Three best trades = 79,841 of the 87,314.
- 30 s check moved by 5 to 25 s: total between +48k and +85k, always positive; single trades change a lot (14 Dec 27k → 11-13k, 16 Dec 10k → −1k).
- Yardstick sensitivity: with only the days from 7 Dec as "previous days" the unit is 37.6 instead of 41.5 on 10 Dec, and S12 would have taken a −14,993 trade there (and +4,657 on 9 Dec).
- Against it: the two-year test (16 Dec, 1-minute history) had 365 S12 trades, −2,010 each, 8 of 8 quarters lost. That test is harsher than our ticks (the first 9 December trades: +15,684 there, +56,920 here), but not by enough to turn −7.3 lakh around.
- Told the user: keep it on paper. S12 stays paper only.
