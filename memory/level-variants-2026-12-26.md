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

## Second round: levels from price movement and liquidity (26 Dec, the user: "not timing .. based on levels movement and liquidity combinations check it")

`research/level_variants_2026-12-26/levels2.py`, `results2.txt`. 26 level definitions × the same 4 rules = 104 versions. Resistance = nearest candidate at least 5 points above NIFTY's 09:15 close, support = nearest below; first touch traded as A4 V6. (The baseline row therefore differs a little from A4 V6 as built.)

- Movement: turning points of yesterday (15 / 30 min either side), of 3 days, prices that turned 2+ / 3+ times, pivot points, yesterday's close.
- Liquidity: biggest OI strike each side, 3 biggest, most traded strikes, volume area (POC, VAH, VAL: option volume at each NIFTY price), high-volume prices, round 100s.
- Combinations: yesterday's high/low at / away from a big OI strike, turning point at a big OI strike / the biggest / a high-volume price / the volume area edge, big OI strike also most traded / at a turning point, turned 2+ times at a big OI strike, high/low at a high-volume price, turning point + big OI + high volume.

**Result: nothing passed.** 8 of 104 up in both years, 0 without the best 5 days, 0 with t above 2 in both years. V6 rule: up in both years on no level. 2025 vs 2026 result across the 104 versions: correlation 0.01 (ranking on 2025 says nothing about 2026). Best on 2025 (A4 rule, 3-day turning points, +7.43 lakh) lost 6.44 lakh in 2026. Largest "up in both": A4 rule on yesterday's high/low at a high-volume price, +70k / +1.70 lakh on 24 and 31 trades. Nothing built.

## Third round: entries and exits (26 Dec, the user: "why hold 60 minutes .. different rules or signals for exit, and for entry also")

`entries_exits.py`, `results_entries_exits.txt`: 4 levels (yesterday's high/low; the same from 11:26; 3-day turning points; biggest OI strike each side) × 5 direction rules (V6, A4, always bounce, always break, whichever confirms first) × 7 entries (at the touch; 1-minute close within 5 / 15 min; close 10 points past; two closes in a row; 5-minute candle close; retest after the confirmation) × 17 exits (hold 15 / 30 / 60 / 120; to 15:15; NIFTY stop 20 / target 40; premium −15/+30, −20/+40, −30/+60, −25/+25; trail 20% / 30% from the peak; level fails; level fails or 60 min; level fails or +50%; NIFTY crosses its 20 EMA; 10-minute structure break) = 2,312 versions.

- Up in both years 214; without the best 5 days 3; t above 2 in both 0. 2025 vs 2026 correlation 0.06. Average version −1.90 lakh (2025), −1.27 lakh (2026). The 2 versions with t above 2 on 2025 both lost in 2026.
- No exit is up on average in both years (best: level fails or 60 min, +5k / −77k). Holding to 15:15 is the worst on 2025 (−7.84 lakh average). V6's rule is the worst direction rule (−3.69 / −1.61 lakh average, 6 of 476 up in both years).
- The 3 that passed are one idea: yesterday's high/low from 11:26, always bounce, entry on a close 10 points back from the level, exits hold 60 / premium −20/+40 / −25/+25 (2025 +4.07 / +4.36 / +3.61 lakh, 2026 +4.71 / +3.58 / +2.90 lakh, 73 and 88 trades).
- **That idea on 2022-2024 (never seen, `holdout_2022_2024.py`, frozen before the run): −59k / −11k / −1.43 lakh over three years, t −0.18 / −0.03 / −0.49; a loss without the best 5 days in every year.** It was luck (3 of 2,312). Nothing built.

## A7 built as a paper strategy (27 Dec, the user: "yes build it")

**Correction to the third round first.** Checking the built strategy against the research showed 76 more engine trade days: `entries_exits.py` read every "15 min" entry with a 5-minute window (`"5 min" in "..., 15 min"`). Fixed; "close 10 pts past, 5 min" added; grid rerun (2,652 versions: 232 up in both years, 3 without the best 5 days, 0 with t above 2 in both; correlation 0.03). The three survivors are the same numbers but their entry is **a close 10 points back within 5 minutes**, not 15. With 15 minutes the same idea is +2.30 / +3.06 lakh (engine), a loss without the best 5 days in both years. 2022-2024: 5 min −59k (t −0.18); 15 min +1.28 lakh (t 0.31). Verdict unchanged: not proven.

**Built:** `A7_LATE_LEVEL_BOUNCE` ("Late Level Bounce", badge A7) in `app/modules/strategies/a_levels.py`, config-driven like A4 V1-V6:
- levels: yesterday's high / low from 11:26 to the close (`A_LEVEL_FROM_MINUTE_BY`), exact candles from the NIFTY history only; no trade that day if the history lacks yesterday, the context knows a later day, or under 90% of the window's candles are there (`A_LEVEL_MIN_COVERAGE`). This closes the 23 Dec wrong-level gap for A7 (A1-A6 unchanged).
- always the bounce (`A_BOUNCE_ONLY_IDS`), wall noted in the trade note but not used; signal `A_PDH_BOUNCE` / `A_PDL_BOUNCE`.
- entry after a 1-minute close 10 points back from the level (`A_CONFIRM_BUFFER_BY`) within 5 minutes of the touch (`A_CONFIRM_MINUTES_BY`); sold after 60 minutes or at 15:15.
- its touches are tracked apart from A1-A6's (`engine._a_levels_late[686]`); standalone (no `experiment_of`), `A_PARAMS`, not in the live broker.
- A1-A6 and A4 V1-V6 logic unchanged. Tests `tests/test_a7_late_bounce.py` (17); full suite 1,399 passed.

**Built A7 through the real engine on 2025-2026** (`engine_a7.py`, `results_engine_a7.txt`): 2025 75 trades, 49% won, +4,54,893 (+97,507 without the best 5 days, 9 of 12 months up, t 1.90); 2026 88 trades, 48% won, +4,24,028 (+27,171, 7 of 12, t 1.60). Research: +4,06,547 / +4,70,590. Same trade days on 154 of 157; +3,714 apart on the shared days.

**Recorded days 10-24 Dec, replay, 10 lots:** 10 Dec +15,755; 11 Dec +957 (2 trades); 15 Dec −22,708; 16 Dec +26,947; 18 Dec +40,510; 23 Dec PE 25400 bought 09:32 at 124.67, open at the recording's end (10:29); none on 14, 17, 21, 22, 24 Dec.

Status: committed (9a4ddeb, Working-BRANCH_v1, not pushed) and deployed to the server 27 Dec 00:41, backend restarted; server tests 1,398 passed. Runs on paper from Mon 28 Dec. Paper only; never live unasked.

## A7 with 12:00 in place of 11:26 (27 Dec, the user: "after 12PM: do backtest")

`after12.py`, `results_after12.txt`; rest as A7; 2022-2026, 10 lots. Both readings tested.
- Level counted from 12:00: 2025 +2.46 lakh, 2026 +1.87 lakh (both a loss without the best 5 days), 2022-2024 −3.68 lakh; five years +65k, t 0.14. From 12:30: five years +1.15 lakh; from 13:00: −1.90 lakh. A7 (11:26): 2025-2026 +9.18 lakh, 2022-2024 −59k, five years +8.60 lakh, t 1.77. Moving the start 34 minutes halves the 2025-2026 result: the 11:26 result is fragile.
- Only touches from 12:00 today: about 10 trades a year; 2025-2026 −1.09 lakh (11:26 levels), −1.68 lakh (12:00 levels). A7's 2025-2026 gain is all from touches before 12:00 (+10.15 lakh; 2022-2024 −1.86 lakh).
Worse than A7 either way. Nothing changed in the build.
