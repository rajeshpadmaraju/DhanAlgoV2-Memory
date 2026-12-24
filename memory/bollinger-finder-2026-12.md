---
name: bollinger-finder-2026-12
description: Strategy finder on bollinger rules, found on 2025, checked on 2026 — 0 pass, 2 watch, 3 fail
metadata:
  type: research
---

# Bollinger rules: what the strategy finder found

**Nothing passed.** 0 PASS, 2 WATCH, 3 FAIL. All amounts: 10 lots, after charges and 0.5% slippage per fill.

- 2,884 combinations were tried on 2025 (247 days); 2,040 had 40 or more trades.
- 552 of those made money, 2 reached t 2.
- **Luck check:** the best real rule has t 2.13. The same search on shuffled days finds 2.27 on a typical run, and the bar is 3.10 (200 runs).

## The finalists

| # | Rule | 2025 | 2026 Jan-Nov | Verdict |
|---|---|---|---|---|
| 1 | BUY: re-entry, 5-min candles, width 2.0 + EMA 20/50 trend + 09:20-10:59; exit at the middle band | +₹3.11 lakh, 68 trades, t 2.13 | −₹1.04 lakh, 38 trades, t -0.81 | **FAIL** |
| 2 | BUY: band walk, 15-min candles, width 2.0 + 09:20-10:59 + IV skew; hold 30 min | +₹2.62 lakh, 49 trades, t 2.01 | −₹1.16 lakh, 54 trades, t -1.27 | **FAIL** |
| 3 | BUY: squeeze breakout, 5-min candles, width 2.5 + EMA 20/50 trend + RSI extreme; hold 30 min | +₹2.00 lakh, 43 trades, t 1.90 | +₹99,111, 38 trades, t 0.67 | **WATCH** |
| 4 | BUY: band walk, 15-min candles, width 2.0 + IV skew; hold 30 min | +₹2.56 lakh, 64 trades, t 1.90 | −₹1.96 lakh, 69 trades, t -1.79 | **FAIL** |
| 5 | BUY: re-entry, 5-min candles, width 2.0 + OI wall within 25 + IV skew; 20% trailing stop | +₹3.59 lakh, 110 trades, t 1.80 | +₹76,133, 124 trades, t 0.27 | **WATCH** |

## Why each one missed

1. 2025: beats luck. 2026: made a loss; t 2.3 or more, profit without best 5 days, profit at double slippage, bands add something.
2. 2025: similar settings profitable, beats luck. 2026: made a loss; t 2.3 or more, profit without best 5 days, profit at double slippage, bands add something. Note: IV skew was looked at on 2026 on 21 Dec.
3. 2025: t 2.0 or more, beats luck. 2026: t 2.3 or more, profit without best 5 days.
4. 2025: t 2.0 or more, similar settings profitable, beats luck. 2026: made a loss; t 2.3 or more, profit without best 5 days, profit at double slippage, bands add something. Note: IV skew was looked at on 2026 on 21 Dec.
5. 2025: t 2.0 or more, similar settings profitable, beats luck. 2026: t 2.3 or more, profit without best 5 days, profit at double slippage. Note: the 25-point wall was looked at on 2026 on 22 Dec. Note: IV skew was looked at on 2026 on 21 Dec.

## More numbers

| # | Without best 5 days, 2025 / 2026 | Double slippage 2026 | Worst day 2025 / 2026 | Deepest fall 2025 / 2026 | Average trade 2025 / 2026 | Same without the bands |
|---|---|---|---|---|---|---|
| 1 | +₹1.15 lakh / −₹2.33 lakh | −₹1.34 lakh | −₹41,351 / −₹48,918 | −₹65,322 / −₹1.59 lakh | +₹4,570 / −₹2,726 | +₹86 / −₹1,545 |
| 2 | +₹40,236 / −₹2.32 lakh | −₹1.57 lakh | −₹19,017 / −₹31,454 | −₹40,010 / −₹1.16 lakh | +₹5,353 / −₹2,139 | −₹1,285 / −₹573 |
| 3 | +₹20,547 / −₹1.45 lakh | +₹66,643 | −₹32,276 / −₹43,769 | −₹32,276 / −₹86,485 | +₹4,653 / +₹2,608 | −₹370 / −₹825 |
| 4 | +₹34,311 / −₹3.13 lakh | −₹2.48 lakh | −₹19,017 / −₹55,964 | −₹36,730 / −₹1.98 lakh | +₹4,007 / −₹2,835 | −₹822 / −₹668 |
| 5 | +₹67,142 / −₹3.48 lakh | −₹24,595 | −₹40,408 / −₹36,331 | −₹85,451 / −₹3.82 lakh | +₹3,261 / +₹614 | +₹185 / −₹182 |

## Month by month (₹ thousand)

| # | Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2025 | +103 | +76 | +31 | +26 | -22 | +5 | -28 | +17 | +19 | +16 | -16 | +85 |
| 1 | 2026 | +6 | -24 | -47 | -70 | +9 | +70 | +10 | +1 | -12 | -7 | -40 | – |
| 2 | 2025 | +60 | +25 | -8 | +47 | +34 | +82 | -15 | +7 | +1 | +26 | +2 | +2 |
| 2 | 2026 | -26 | -14 | -11 | +40 | -24 | -23 | -45 | +24 | -18 | +7 | -24 | – |
| 3 | 2025 | +4 | +54 | +42 | +20 | +0 | +6 | -3 | +13 | +62 | +32 | -18 | -11 |
| 3 | 2026 | +8 | +10 | +12 | -30 | +7 | -2 | +92 | -4 | -9 | -31 | +44 | – |
| 4 | 2025 | +34 | +20 | -5 | +44 | +25 | +82 | +17 | +7 | -5 | +20 | +18 | +0 |
| 4 | 2026 | -19 | -70 | -15 | +26 | -16 | -37 | -45 | +21 | -23 | +7 | -26 | – |
| 5 | 2025 | +34 | +27 | +79 | +74 | -57 | +80 | -69 | +46 | +31 | +88 | -54 | +80 |
| 5 | 2026 | +4 | -1 | -193 | -91 | -29 | +204 | +21 | -24 | +62 | +33 | +88 | – |

## By signal, 2025 (combinations with 40+ trades)

| Signal | Tried | Profitable | Average trade | Average trade without a partner |
|---|---|---|---|---|
| re-entry | 658 | 240 | −₹694 | −₹1,675 |
| squeeze breakout | 508 | 107 | −₹1,542 | −₹2,018 |
| band walk | 636 | 131 | −₹1,666 | −₹2,559 |
| middle pullback | 147 | 43 | −₹864 | −₹735 |
| quiet bands (selling) | 91 | 31 | −₹232 | −₹135 |

Best t among buying rules 2.13 (shuffled bar 2.80), among selling rules 1.69 (shuffled bar 3.01).

## Our recorded days (3-21 Dec 2026, 13 days, real bid/ask)

A check of the fills, too few trades to prove anything.

| # | Trades | Net | To 15 Dec: recorded | To 15 Dec: 1-minute history |
|---|---|---|---|---|
| 1 | 3 | +₹52,400 | 3 trades, +₹52,400 | 3 trades, +₹45,647 |
| 2 | 1 | +₹14,620 | 0 trades, +₹0 | 0 trades, +₹0 |
| 3 | 4 | −₹17,719 | 2 trades, −₹52,766 | 2 trades, −₹57,370 |
| 4 | 1 | +₹14,620 | 0 trades, +₹0 | 1 trades, −₹26,815 |
| 5 | 3 | +₹7,576 | 3 trades, +₹7,576 | 4 trades, −₹11,850 |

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
