# S12, second same-side signal, +8% / -10% (backtest 19 Dec 2026)

User's rule: skip the day's first S12 signal; if the second signal is on the same side (CE/CE or PE/PE), buy it; sell at +8% (limit) or -10% (stop), whichever first; else 15:10. November and December 2026, 10 lots, after charges. S12's own engine with the day stop off. `research/s12_second_signal_2026-12-19/` (`run.py`, `results.txt`).

| Period | Data | Rule | S12 as it is, same days |
|---|---|---|---|
| November (20 days) | 1-minute option history | 9 trades, 5 won, **+7,074** | 29 trades, -39,410 |
| 1-18 December (14 days) | our recordings (ticks; 30 s chain before 6 Dec) | 5 trades, 2 won, **-14,023** | 16 trades, +67,499 |
| Both | | 14 trades, 7 won, **-6,949** | 45 trades, +28,089 |

- Every exit was the target or the stop; none reached 15:10. Most trades ended within 2 to 25 minutes.
- +8% = about +3,700 to +10,000 a trade at 10 lots; -10% about -3,600 to -14,000 (stops fill a bit worse: gaps, 0.5% slippage).
- 1-15 Dec on the 1-minute history instead: 4 trades, +5,982 (the 3 Dec signals come at other times there): the result depends on which data is used; the sample is small.
- Rule against S12 on the same second signals: better on November, worse in December.
- Not a proven edge: 14 trades. Stays an idea; S12 stays paper only.
