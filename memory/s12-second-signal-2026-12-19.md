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

## Second try: +10% target, -5% stop (user, 19 Dec)
| Period | Rule +10% / -5% | (+8% / -10%) |
|---|---|---|
| November | 9 trades, 3 won, **-2,241** | +7,074 |
| 1-18 December (recordings) | 5 trades, 2 won, **+1,191** | -14,023 |
| Both | 14 trades, 5 won, **-1,050** | -6,949 |
- The same 14 trades; only the exits change. Losses smaller (-1,950 to -7,700), wins larger (+4,600 to +12,800), but only 5 of 14 reach +10%.
- Three November trades stopped at -5% that went on to S12's own profit (5 Nov +13,068, 18 Nov +13,910): the tight stop cuts them.
- Still no proven edge (about zero over 14 trades). Results: `results-target10-stop5.txt`.

## Every S12 signal with +10% target / -5% stop (user: "ignore all this", 19 Dec)
`all_signals.py`, `results-all-signals-t10-s5.txt`. Same signals and prices; one trade at a time; day stop Rs 1,000/lot (never reached).
| Period | +10% / -5% | S12 as it is |
|---|---|---|
| November (1-minute history) | 29 trades, 8 won, **-12,362** | -39,411 |
| 1-18 December (recordings) | 16 trades, 8 won, **+39,060** | +67,500 |
| Both | 45 trades, 16 won, **+26,698** | +28,089 |
- Every exit was target or stop (none to 15:10); adding S12's own exits changes nothing (they always come later).
- Cuts November's loss by 27k, gives up 28k of December's gain (14 Dec +27,065 became -4,114). Same total as S12; no proven edge.

## Every S12 signal with +20% target / -10% stop (user, 19 Dec)
`results-all-signals-t20-s10.txt`. Longer trades: 9 signals skipped because our trade was still open, 2 days hit the day stop.
| Period | +20% / -10% | (+10% / -5%) | S12 as it is |
|---|---|---|---|
| November | 22 trades, 6 won, **-17,985** | -12,362 | -39,411 |
| 1-18 December | 14 trades, 6 won, **+29,580** | +39,060 | +67,500 |
| Both | 36 trades, 12 won, **+11,595** | +26,698 | +28,089 |
- With S12's own exits as well (whichever first): -60,114 + 68,357 = +8,243.
- 25 Nov alone +64,935 (three +20% trades): without that day November is -82,920. Worse than +10% / -5%.

## Every S12 signal, -5% stop + S12's own exits, no target (user, 19 Dec)
`results-all-signals-stop5-own-exits.txt`, sweep `results-stop-sweep-own-exits.txt`.
| Period | -5% stop + own exits | S12 as it is |
|---|---|---|
| November | 29 trades, 8 won, **-3,670** | -39,411 |
| 1-18 December | 16 trades, 7 won, **+50,062** | +67,500 |
| Both | 45 trades, 15 won, **+46,392** | +28,089 |
- Best of all exits tried. The stop cut 14 Dec (+27,065 -> -4,114) but saved more on the losers.
- Stop level matters a lot (Nov + Dec): 3% +12,324 | 4% +68,318 | 5% +46,392 | 6% +34,203 | 7% +40,926 | 8% +23,497 (no stop +28,089). November swings from -56k to +14k with 1 point of stop: noisy.
- Every stop level beats or matches S12 alone in total; 4-5% best. 45 trades, 2 months: not proven. Worth a paper version (S12 + 5% stop) to collect evidence; the user decides.

## 4% stop + S12's own exits (user, 19 Dec)
`results-all-signals-stop4-own-exits.txt`. November 29 trades, 8 won, **+14,247**; December 16 trades, 7 won, **+54,071**; both **+68,318** (5%: +46,392).
- Same trades and same 15 winners as 5%: every stop just loses about 1% less (about +900 a stop, 28 stops -> +22k).
- 3% loses the winners: November 2 won of 26, -48,781. So 4% sits right next to a cliff; the best value on 45 trades is partly luck.
- Fix on 19 Dec: 18 Dec trades now kept in `s12_trades_2026-12-18.json` (sorted by time; the server lists newest first, which skipped the 10:53 trade in one run).

## 2025 test of the 4% stop + S12's own exits (user, 19 Dec): FAILS
`year2025.py`, `results-2025-stop4.txt`, `results-2025-stop-sweep.txt`. 1-minute history, same simulation, 247 days.
- 235 trades, 47 won (20%), **-4,41,217**; S12 as it is -4,08,850. **0 of 12 months in profit**; worst April -91,359; drawdown -4,41,648.
- 163 trades hit the stop (-6,13,640); 72 S12 exits (+1,72,423). 33 signals skipped by the day stop.
- Other stops 2025: 5% -3,84,674, 7% -4,67,063, 10% -4,20,722 (1 month in profit). No stop level saves it.
- So the Nov-Dec 2026 gain (+68k) was those two months. Do NOT build "S12 + 4% stop". S12 stays paper only (matches the two-year retest of 16 Dec).

## 2026 (1 Jan - 15 Dec, 1-minute history) with the 4% stop + S12's own exits (user, 19/20 Dec): FAILS
`results-2026-stop4.txt`, `results-2026-stop-sweep.txt` (`year2025.py` with YEAR=2026).
- 234 trades, 50 won, **-2,93,709**; S12 as it is -5,77,328. 3 of 12 months in profit (Jun +4,002, Nov +14,247, Dec 1-15 +14,413).
- Worst months Oct -82,860, Jan -74,901, Apr -56,477. Drawdown -3,65,395. 175 stops (-7,14,327), 59 S12 exits (+4,20,618).
- Other stops: 5% -2,14,023 (3 months), 7% -3,25,899, 10% -4,06,029. The stop halves S12's 2026 loss but never makes it profitable.
- With 2025: two full years lose. Final: do not build; S12 stays paper only.

## S15 Hybrid with the 4% stop, 2026 (user, 20 Dec): FAILS
`results-S15-2026-stop4.txt`, `results-S15-2026-stop-sweep.txt` (`STRAT=S15_HYBRID YEAR=2026 year2025.py`; S12 rerun unchanged at -2,93,709).
- 832 trades, 158 won (19%), **-4,75,439**; S15 as it is (engine, day stop off) -8,93,653. 3 of 12 months in profit (Jan +63,380, Aug +18,882, Dec 1-15 +4,882).
- 630 stops -17,44,576; 202 own exits +12,69,137. 75 signals skipped by the day stop. Drawdown -5,89,008.
- Other stops: 5% -6,42,134, 7% -7,40,578, 10% -4,44,763 (4 months). Halves the loss, never profitable.

## Small targets and stops on 2026 (user, 20 Dec): NONE positive
`grid.py`, `grid-2026.txt`, `results-*-2026-t2-s2.txt`. Every signal, +T% / -S%, else 15:10, T and S each 1, 1.5, 2, 3, 4, 5%.
- +2% / -2%: S12 250 trades, 76 won, -3,10,202 (generous -2,26,165); S15 900 trades, 283 won, -7,13,212 (generous -4,71,923). 0 of 12 months.
- Grid: 0 of 72 cells positive for S12 and 0 of 72 for S15 (careful and generous counting). Best S12 +2%/-5% -1,84,691 (generous); best S15 +1.5%/-1% -3,83,721 (generous).
- Why: at 10 lots a 1-2% move is Rs 1,000-2,500, charges about 500 a trade plus spread; entries are about 1 in 3 right. Matches "scalping does not work" (17 Dec).

## S8 Adaptive (the LIVE strategy) with the 4% stop, 2026 (user, 20 Dec): FAILS
`results-S8-2026-stop4.txt`, `results-S8-2026-stop-sweep.txt`.
- 913 trades, 222 won (24%), **-5,86,838**; S8 as it is (engine on the 1-minute history, day stop off) -7,39,229. 1 of 12 months in profit (Feb +20,008).
- 633 stops -17,55,826; 280 own exits +11,68,988. 61 signals skipped by the day stop. Drawdown -6,40,642.
- Other stops: 5% -7,12,325, 7% -8,85,018, 10% -5,88,634 (4 months). Never profitable.
- S8 itself: 2026 history -7.39 lakh, only Feb, Nov, Dec positive; matches the two-year retest (16 Dec). Live S8 continues by the user's decision (16 Dec); user buys and sells by hand since 18 Dec.
