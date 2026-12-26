# A4 V6 with other highs and lows (26 Dec 2026)

The user's idea after the 23 Dec paper trade: the server built 22 Dec's high from 11:26 onward (25,450.60, real 25,609.55) and A4 V6 traded it. "Maybe different high and low assumptions might work; create variations and see which is best."

**Paper check 16-24 Dec first.** A4 V6 ran on paper on 23 and 24 Dec only. 23 Dec +38,427 is not real: wrong level (late start on 22 Dec), token refused from 10:30 so no 60-minute exit, closed 24 Dec 09:05 at the last price seen (200.74; the option closed 23 Dec near 110). 24 Dec +9,044 is real and matches the replay to the rupee. Recorded-day replay 16-24 Dec: −29,766; 1-minute backtest: −28,743. Two gaps, not fixed: (1) a late start gives a wrong yesterday's high/low next morning and the A strategies trade it; (2) a carried-over paper trade is closed next morning at an old price and booked as a result.

**Variations** (`research/level_variants_2026-12-26/levels.py`, `results.txt`): 19 definitions of the two levels × 4 rules = 76 versions. Everything else as A4 V6 (confirmed within 15 min, ATM, 60 minutes or 15:15, 10 lots, charges). Dhan 1-minute candles + option history, 484 days; 2025 to choose, 2026 (to 24 Dec) to check.

- Levels: yesterday full day; yesterday from 10:15 / 11:26 / 12:15 / 13:15 / 14:15 / last 45 min; yesterday first 15 / 30 / 60 min / until 11:26; yesterday 10:15-14:15; last 2 / 3 / 5 days; today's first 15 / 30 / 60 min / until 11:26.
- Rules: V6 (wall → bounce, no wall → break), A4 (the reverse), always bounce, always break.

**Result: nothing passed.**
- V6 rule: no level is up in both years. From 11:26: 2025 −57k, 2026 −1.65 lakh. Best 2025 (last 5 days, +3.72 lakh) lost 2.81 lakh in 2026.
- 9 of 76 up in both years; 0 of 76 up in both years without the best 5 days. No t-value above 2 in either year.
- Closest: always bounce at yesterday's high/low from 11:26: 2025 +1.43 lakh, 2026 +2.69 lakh, 8 and 9 months up of 12, but −2.34 lakh / −1.17 lakh without the best 5 days, t 0.43 / 0.89. A4 as built: +2.52 / +2.69 lakh, same weakness (known).
- Today's opening-range levels lose with every rule in 2025, most of them heavily.

Nothing built. `days.pkl` (77 MB) is rebuilt by the script and not committed.
