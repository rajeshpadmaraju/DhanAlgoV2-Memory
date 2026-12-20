# S8: search over market conditions and their combinations (21 Dec 2026)

The user asked to try "permutations and combinations" of conditions (cross, trend, signal...) to find when to take an
S8 signal and when it is risky. `research/s8_conditions_2026-12-21/` (run.py, results.txt).

Data: 1,410 S8 trades of 2025 + 2026 (16 Dec retest, 1-minute option history, 10 lots, after charges). 15 conditions
read at the last finished 1-minute candle before each signal: side, signal type, time, EMA50/SMA200, EMA20/EMA50,
price/EMA50, RSI, ADX, day move, place in day range, time since the cross, trade number of the day, after a win/loss,
weekday, option price. Every single condition, and all 629 pairs with 30+ trades in each year. Judged on 2025 and
2026 separately.

- **No single condition is positive in both years** (out of ~50 values). Trend agreement (either cross, price, RSI) makes
  no consistent difference.
- **Pairs: 66 positive in 2025, only 7 of them also positive in 2026; pure chance gives about 10 (up to 16).** So fewer
  survive than luck alone would give: nothing real. The 7 are all near zero (+21 to +777 per trade in 2026).
- **The 10 best pairs of 2025 are ALL negative in 2026** (e.g. Monday 10:30-11:30: +2,585 → −1,175).
- "Skip the 10 worst pairs of 2025": 2025 +937 per trade (fitted), 2026 −808 (still losing; plain S8 −1,208).
- Somewhat consistent "worse than average" spots (still only hints): QUIET_PE signals (−2,110 / −2,106), ADX > 30
  (−2,395 / −1,806), ADX 20-30 on the 2nd trade of the day (−3,954 / −3,798), a cross under 30 minutes old at
  10:30-11:30 (−3,166 / −3,666), option price 120-200 (−4,356 / −1,600). Cheap options (< ₹60) are about break-even
  both years (−155 / −10) only because less money is at stake.
- Conclusion told to the user: S8's entries have no edge that these filters can uncover; filters only shrink the loss
  by trading less. Caveat: the history test is harsher than live (about ₹874 per S8 trade on recorded days).

## The same search for every strategy (all_strategies.py, results_all_strategies.txt)
17 strategies, 2025 + 2026, per strategy every condition and pair (7,872 with 30+ trades in each year).
- As built: every strategy loses in both years except S10 in 2026 (+174 per trade, t +0.3; 2025 −1,107).
- **Positive in both years: 240. Pure chance gives 256 (up to 310).** With t ≥ 1.5 in both years: **0**. Nothing real.
- High win rate is not profit: 358 conditions win 60%+ of trades in both years, only 4 make money in both. S1_FADE_V5
  wins 80% of trades (2025) and loses −1,231 per trade: small wins, big losses.
- Least bad leads, if anything is paper-watched: fades at 12:30-13:30 (S17 +2,210 / +710, V2/V3 +1,626 / +690),
  S10 with ADX 20-30 against the day's move (+695 / +1,794). All within chance.
