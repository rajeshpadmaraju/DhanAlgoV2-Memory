## What this means

- Do not build a Bollinger strategy from these rules. The best 2025 rule is no better than what the same search finds when signals and prices come from different days.
- Three of the five finalists turned into losses in 2026. The two WATCH rules made money in both years, but in each year most or all of it came from the best 5 days.
- Selling the straddle when the bands are narrow does not help: the average trade lost in 2025.
- Partners made the average trade less bad for three of the five signals (re-entry, squeeze breakout, band walk), but it stayed negative for all five. Pairs were tried only where both partners had already helped, which flatters these averages.
- Limit: a weak real edge could still be missed. The bar (t about 3.1 over one year) catches strong rules only.

## Rules, exactly

- Candles run on from the day before, as on the NIFTY 50 chart. Bands: 20 candles. Buying signals: width 2.0 and 2.5.
- **Re-entry:** the last candle closed outside a band, this one closes inside: trade back towards the middle.
- **Squeeze breakout:** the band width was among its lowest 20% of 5 days on one of the 5 candles before; first close outside: follow it.
- **Band walk:** second close in a row outside the same band: follow it.
- **Middle pullback:** the middle band moved at least half a standard deviation in 5 candles, a close beyond the outer band in the last 10, price touched the middle and closed back on the trend side: follow the slope.
- **Quiet bands:** width among the lowest 20% (or 10%) of 5 days and price inside: sell the ATM straddle, 25% stop on each leg. The plan said width 2.0 / 2.5 here too, but that setting makes no difference to how narrow the bands rank, so 20% / 10% was used.
- Entries 09:20-14:45 (not from 13:00 on expiry day), everything closed by 15:10, 15-minute pause after an exit, day stop ₹1,000 per lot, options under ₹20 skipped.
- IV skew limits (0.32 and 1.50) were set on 2025 and kept for 2026.

## Can the test be trusted?

- The indicators equal the website's chart code.
- Prices: all 141 A4 trades of 2025 give the study's net exactly; the E1 straddle gives all 12 months of 2025 exactly.
- 25 trades of the finalists worked out again from the raw files with separate code: all agree (signal, entry, exit, net; the partners were not re-checked by hand).
- 100 random ideas: 29 had a rule that met the 2025 conditions, 3 also beat the luck check. A planted good rule gets PASS on the whole path; random signals do not.
- On the recorded days, rules 4 and 5 each took one trade fewer than on the 1-minute history. Not traced; both use IV skew, which comes from a different source there.
- 2026 was opened once for these finalists, after they were committed (`opened_2026.log`).

## Using the tool again

`research/strategy_finder/`: copy `ideas/bollinger.py`, change the signals, then run `finder.py find NAME`, `check NAME`, `recorded NAME`, `report NAME` with the backend's `.venv`. A search takes about 20 seconds.
Commit the finalists before `check`. Every new idea checked on 2026 uses that year up a little more: after a few ideas, a 2026 pass means less.
