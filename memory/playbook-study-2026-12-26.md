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
- Rule 3 needs Dhan's IV per strike live. Compared on the recorded December days: the live chain's skew gives the same
  side as the history in 23 of 25 readings (all 12:00 ones); the OI walls agree within a few points. Near expiry the
  history's IV level is much higher than the live chain's (another time-to-expiry convention), the skew less so.
- In robust.py the six fresh days carry a wrong days-to-expiry for 23 and 24 Dec (the calendar ended there); it changes
  no rule 1 result (23 Dec was not busy enough anyway).

## Built: P1-P3, the playbook (paper only), 26 Dec 2026
Backend be8babc, website 038498f, both pushed. Deployed 26 Dec 2026 21:40 IST (1,345 server tests passed) and the
backend restarted: 39 strategies listed, P1-P3 among them; live settings unchanged (S8, 5 lots, day stop 5,000).
Previous code: `data/backup/code-before-playbook-2026-12-26.tgz`. First trading day Mon 28 Dec 2026 (a day before
expiry). The server's NIFTY history was completed on 26 Dec (scripts.nifty_history download 2026).
- `app/modules/strategies/playbook.py`: the facts (days_to_expiry, atr, range_squeeze, range_used, gap, drift,
  long_trend, short_trend, wall_up, wall_down, walls_gap, iv_skew, skew_side), `judge`, entries and exits.
  A play is data: `cfg.PLAYBOOK[id] = Play(code, kind, entry_from, entry_until, exit_minute, conditions, leg_stop_pct,
  hold_minutes, direction)`. A new play = an id, one PLAYBOOK line, a registry entry, a `_detect_pN` hook.
- **P1_EXPIRY_EVE_STRADDLE** (rule 1), **P2_BOXED_IN_STRADDLE** (rule 2): sell the ATM call and put with E1's mechanics
  (e1_expiry_straddle functions now take strategy id, stop and exit time; E1 unchanged). Members of S6_FAMILY_IDS and
  the new STRADDLE_SELLER_IDS. **P3_SKEW_TREND** (rule 3): a bought option, time exit only (120 min or 15:10).
- Each play decides once a day at the first 30 s check in its 5-minute window; an unknown fact is tried again until the
  window ends. The strategy page shows the rule and "Today: ..." (what it decided and why) from `rules.exit_text`.
- Daily facts come from the NIFTY history; the short trend and today's range from b_bands.observe (5-minute candles,
  earlier days in front). So the NIFTY history must be complete: `server.sh auto-stop` now runs `server.sh history`
  (scripts.nifty_history download --anytime) after the 15:35 stop. 22 Dec 2026 had a half-recorded day; filled 26 Dec.
- Tests: tests/test_playbook.py (33); 1,346 pass. Not in the live broker's SUPPORTED_STRATEGIES.
- Real engine on the recordings (scripts.replay, 10 lots) against the study: 14 Dec P1 -39,184 (study -34,694), 21 Dec
  P1 +5,151 (+5,040) and P3 +204 (+363), 10 Dec P3 +30,522 (+31,746), 24 Dec P3 +13,525 (+14,894); no trade on the
  nine other days in both. 22 Dec: P3 -9,708 (the study had no NIFTY candles for that day).

## P3 in 2026, month by month (results_p3_2026.txt; the user asked 26 Dec)
59 trades to 24 Dec (24 calls, 35 puts), 54% won, +279,575 (10 lots, after costs); average win +20,112, average loss
-13,482; 8 of 12 months up; deepest fall 84,675. **November alone is +198,694, and without the best 5 days the year is
-23,025** (best: 6 Nov +85,490, 24 Mar +63,748, 20 Nov +60,647, 4 Nov +52,784, 12 May +39,932). Worst day 5 May
-32,503 (an expiry-day put that went to 1.50: there is no stop, the most a trade can lose is its premium).
So P3 lives on a few trend afternoons a year; most months are small either way.

## P3 with a stop: none helps (p3_stops.py, results_p3_stops.txt; 26 Dec 2026)
The user asked to lock P3 as the base and try versions with a stop loss. Same 273 trades (2022 to 24 Dec 2026), only the
sale changes; 22 versions; stops watched on every minute's low, filled at the stop price or a minute late (same picture).
- Base: +15.84 lakh, +5,802 a trade, t 3.82, 2026 +2.80 lakh, worst trade -51,797.
- Stop on the option price: 10% +4.0 lakh, 20% +8.8, 30% +11.2, 40% +12.0, 50% +14.5, 60% +15.3 lakh. The tighter, the
  worse; none beats the base in total, and no year is better with a stop of 40% or less. 2026: 20% stop 0, 30% +1.28 lakh.
- Trailing stops 15-40%: +0.9 to +10.5 lakh. NIFTY-points stops 20-75: +3.9 to +14.0 lakh. Out at 30/60/90 minutes if
  losing: +8.1 / +10.9 / +13.9 lakh. 30% stop with half sold at +50%, or moved to the buy price after +30%: +9.3 / +10.0.
- The worst single trade hardly improves (30% stop: -34,960; 50% stop: -52,733) and the deepest fall of 2026 gets
  bigger with tight stops (85k without, 150k with 30%), because winners are stopped out on the way.
- Decision: P3's rule stays as built. Any change goes into a version (P3 V1...), never into the base.

