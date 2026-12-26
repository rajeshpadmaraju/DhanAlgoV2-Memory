# Playbook study: rules from many market facts, 2026 first, then all five years (26 Dec 2026)

The user asked for new working strategies: one "complex" strategy with many parameters (long and short trend, gap up /
gap down, drift from the open, liquidity levels, patterns, maybe Sensex), tested on 2026, and gave full control.
Code and results: `research/playbook_2026-12-26/` (build.py, rules.py, search.py, search_all.py, robust.py, results_*.txt).

## Data
- NIFTY: Dhan's own 1-minute candles 2022-2026. Options: Dhan's 1-minute history, ATM +-10 strikes, OI and IV.
- New on 26 Dec (the user pasted a token): Dhan's 1-minute candles of Sensex, Bank Nifty and India VIX, 2022-2026.
  Script `research/history/index_download.py`; on the server in `data/index/`, on the Mac in `data/server/index/`
  (`sensex|banknifty|vix-1m-YEAR.csv.gz`, same columns as the NIFTY history). Option history 16-24 Dec added too.
- 10 lots (650), 0.5% slippage on every fill, all charges. Decided at a minute's close, filled at the next open.

## What was tried
- 20 up/down signals (gap, drift from open, last 30 min, long trend, 5-day move, short trend, day average, yesterday's
  range and close, first 15 minutes, room to the OI walls, IV skew, writer flow, put/call OI, yesterday's candle, IV
  change, Bank Nifty, Bank Nifty against NIFTY, Sensex against NIFTY, VIX change), alone, two agreeing, two disagreeing,
  followed or faded.
- 38 conditions (days to expiry, monthly expiry, weekday, shrinking / growing daily ranges, gap size, quiet / busy so
  far, ADX, expensive / cheap options, IV and VIX moves, OI walls close / far, long trend).
- 9 entry times 09:20-14:00. Trades: buy one option (5 exits), debit spread, credit spread, sell both at the money with
  25% stops (to 15:10 or 120 min), iron fly.

## Results
1. **2026 alone (282,340 rules with 30+ trades): nothing is better than luck** in any family (best t 3.3-3.8, shuffled
   days give the same). Rules that won in 2026 lose in 2022-2025: direction rules with t >= 2.5 in 2026 average
   -793 a trade there. One year cannot pick a rule.
2. **All five years together (503,649 rules with 100+ trades; kept: profit in 4+ years and in 2026):**
   - Rule 1, beats luck (t 4.41, bar 4.13): **day before expiry, busy morning (range so far >= 0.65 of the 10-day
     average range), sell both at 12:00, 25% stop per leg, out 15:10.** 128 trades, 70% won, +7,723 a trade, every year up.
   - Rule 2, beats luck (t 4.31): **boxed in between OI walls (biggest call OI above + biggest put OI below within 100
     points) and daily ranges shrinking (10-day average range under 0.85 of the 50-day), sell both at 10:30.** 112
     trades, 70% won, +5,879 a trade, every year up.
   - Rule 3, just above luck (t 3.71, bar 3.65): **busy day, IV skew and the short trend agree: buy that option at
     12:00, sell after 120 minutes.** Skew = IV of the put 150 below minus IV of the call 150 above; high (>= 2.24) =
     call, low (<= 0.65) = put; short trend = EMA 20 against EMA 50 on 5-minute candles. 271 trades, 52% won, +5,789 a
     trade, every year up. NIFTY itself moves that way (+16 / -13 points 12:00-14:00, t 3.0 / -2.7), and the opposite
     trade loses 8,212 a trade (t -5.5). Same lead as the skew signal of the 21 Dec study.
   - Direction spreads: none beat luck. Iron fly and selling 3+ days before expiry lose in every year.
3. **Stress (robust.py):** all three stay positive at nearby times, other limits, stops 15-30%, stops filled at the
   minute's worst price and double slippage. But the exact time flatters them: rule 1 is +7.7k at 12:00 and +3.4k to
   +3.9k at 11:45 / 12:15; rule 2 +5.9k at 10:30, +2.9k at 10:15, +4.7k at 10:45. Expect about half the best figure.
   Without stops both selling rules lose (worst day -150k).
4. Together, 10 lots each: 425 trade days, +7.7 / +4.3 / +5.6 / +5.8 / +8.9 lakh for 2022-2026, 10 of 12 months of
   2026 up, deepest fall 1.37 lakh, worst day -52k. Fresh days 16-24 Dec (not in the search): 3 trades, +20k.
5. **Monthly expiry: no help.** Selling on monthly expiry days is weaker than on weekly ones (+2,072 against +5,709 at 09:20).
6. **Sensex, Bank Nifty, VIX: nothing dependable.** Best: 10:00 credit spread following Bank Nifty stronger than NIFTY
   on a VIX-up day (t 3.94, below its luck bar 4.59). Not built.
7. Gap up / gap down, long trend, drift from open, yesterday's high / low: no rule that holds. Same as earlier studies.

## Limits
- Rules 1-3 were found using 2026 as well, so there is no untouched year left; only the six fresh December days.
- Selling options: margin about Rs 1.3-1.6 lakh per lot, loss not capped, results depend on stops filling close to their price.
- Rule 3 needs Dhan's IV per strike live; the history's IV and the live chain's IV have not been compared yet.
