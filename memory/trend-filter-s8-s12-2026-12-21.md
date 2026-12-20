# Trend filter on S8 and S12, 2026 (21 Dec 2026)

The user's idea: take an S8 / S12 trade only when the 1-minute trend agrees with the signal on BOTH crosses:
CE only when EMA20 > EMA50 and EMA50 > SMA200; PE only when both are below. Otherwise no trade.

Data: the 16 Dec retest's trades (real engine on Dhan's 1-minute option history, 10 lots = 650 qty, after charges,
day stop ₹1,000/lot), 1 Jan - 15 Dec 2026; trend from Dhan's exact 1-minute NIFTY candles, read on the last FINISHED
minute before the entry (no look-ahead). Code/output: research/history/trend_filter.py, results_trend_filter.txt.

| | trades | won | net | per trade | t |
|---|---|---|---|---|---|
| S8 all | 771 | 43.2% | −931,153 | −1,208 | −3.0 |
| S8 taken by the rule | 430 | 44.4% | −418,545 | −973 | −1.8 |
| S8 skipped, trend mixed | 206 | 40.8% | −513,769 | −2,494 | −3.8 |
| S8 skipped, both crosses against | 135 | 43.0% | +1,162 | +9 | 0.0 |
| S12 all | 180 | 40.0% | −362,381 | −2,013 | −2.8 |
| S12 taken by the rule | 0 | | | | |

- S8: the rule halves the loss, but only because it drops the "mixed" times (EMA20/50 and EMA50/200 disagree), the
  worst trades. Trades WITH the trend (−973 each) did no better than trades AGAINST it (+9 each): no directional edge.
  Taken trades still lose in 8 of 12 months (positive: Feb, Mar, Nov, Dec). EMA50/SMA200 alone gives the same (−958).
- S12 never passes: it buys a PE after NIFTY ran far ABOVE its average (and a CE after far below), i.e. always against
  the trend by design; 168 of 180 signals had both crosses against them.
- Caveat: this 1-minute history test is harsher than the live recording (S8 about ₹874 per trade on the 9 recorded
  days); even with that added back the rule is about break-even, not a proven edge. One test, not tuned.

## Follow-up: EMA50/SMA200 only, "first the cross, then the strategy's signal" (same day)
The user then asked: CE only when EMA50 > SMA200, PE only when below, and the cross must come first, then the
strategy's own signal on that side. Per trade, 10 lots, after charges, 2026 (trend_filter_50_200.py,
cross_then_signal.py, results_*.txt):

| version | S8 trades | S8 per trade | S8 net | S12 trades | S12 net |
|---|---|---|---|---|---|
| all trades | 771 | −1,208 | −931,153 | 180 | −362,381 |
| A. last cross on the signal's side | 459 | −1,013 | −465,013 | 11 | +14,933 |
| B. ...and the cross was today | 293 | −978 | −286,434 | 4 | +3,381 |
| C. only the first signal after each cross | 211 | −1,824 | −384,895 | 10 | +19,396 |
| D. signal within 60 min of the cross | 138 | −1,475 | −203,486 | 0 | |
| D. within 30 min | 83 | −1,325 | −109,996 | 0 | |
| signal AGAINST a cross of today | 172 | −2,043 | −351,369 | 130 | −283,165 |

S8 loses in every version (−978 to −1,824 per trade, at best 5 of 12 months positive). Being against a fresh cross is
clearly worse (−2,043), but being with it does not make S8 win. S12 is positive only on 4-11 trades: too few to say
anything. 537 EMA50/SMA200 crosses on 1-minute candles in 2026 (about 2 a day): on this chart it is a short-term signal.

## Follow-up 2: the cross TODAY between 10:00 and 14:30, then the strategy's signal on that side
(cross_window_years.py, results_cross_window_years.txt; 10 lots, after charges)

| | 2025 S8 | 2026 S8 |
|---|---|---|
| all trades | 639, −1,255 each, −802,163 | 771, −1,208 each, −931,153 |
| the rule | 100, **−2,827** each, −282,703 | 148, **−672** each, −99,397 (6 of 12 months +) |

S12: 0 trades in both years (it never signals with the trend). The 2026 improvement does NOT hold in 2025: there the
rule makes S8 worse than taking every trade. The rule was the 5th version tried on 2026, so the 2026 figure was
partly luck. Conclusion: no version of the EMA50/SMA200 filter gives S8 or S12 an edge.
