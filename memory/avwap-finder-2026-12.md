---
name: avwap-finder-2026-12
description: Strategy finder on avwap rules, found on 2025, checked on 2026 — 0 pass, 2 watch, 3 fail
metadata:
  type: research
---

# AVWAP (anchored VWAP) rules: what the strategy finder found

**Nothing passed.** 0 PASS, 2 WATCH, 3 FAIL. All amounts: 10 lots, after charges and 0.5% slippage per fill.

- 9,358 combinations were tried on 2025 (247 days); 5,989 had 40 or more trades.
- 1979 of those made money, 35 reached t 2.
- **Luck check:** the best real rule has t 3.29. The same search on shuffled days finds 2.55 on a typical run, and the bar is 3.30 (200 runs).

## The finalists

| # | Rule | 2025 | 2026 Jan-Nov | Verdict |
|---|---|---|---|---|
| 1 | BUY: reclaim of the AVWAP from the start of the expiry week, 3-min candles + EMA 20/50 trend + 09:20-10:59; hold 30 min | +₹3.22 lakh, 41 trades, t 2.62 | −₹41,105, 37 trades, t -0.59 | **FAIL** |
| 2 | BUY: pullback to the AVWAP from the start of the expiry week, 15-min candles + EMA 20/50 trend; hold 60 min | +₹3.54 lakh, 73 trades, t 2.56 | −₹3.24 lakh, 70 trades, t -1.78 | **FAIL** |
| 3 | SELL straddle: pinned within 0.10% of the AVWAP from today's open for 6 candles, 3-min candles + ADX under 20 + 11:00-13:29; hold to 15:10 | +₹3.77 lakh, 113 trades, t 2.32 | −₹2.03 lakh, 89 trades, t -1.09 | **FAIL** |
| 4 | BUY: 2 deviations away from the AVWAP from today's open, 5-min candles + ADX over 25 + IV skew; hold 30 min | +₹2.55 lakh, 59 trades, t 2.11 | +₹1.47 lakh, 77 trades, t 1.00 | **WATCH** |
| 5 | BUY: reclaim of the AVWAP from the start of the expiry week, 3-min candles + EMA 20/50 trend; hold 30 min | +₹3.11 lakh, 87 trades, t 2.07 | +₹31,934, 80 trades, t 0.26 | **WATCH** |

## Why each one missed

1. 2025: beats luck. 2026: made a loss; t 2.3 or more, profit without best 5 days, profit at double slippage.
2. 2025: beats luck. 2026: made a loss; t 2.3 or more, profit without best 5 days, profit at double slippage, AVWAP lines add something.
3. 2025: beats luck. 2026: made a loss; t 2.3 or more, profit without best 5 days, profit at double slippage, AVWAP lines add something.
4. 2025: beats luck. 2026: t 2.3 or more, profit without best 5 days. Note: IV skew was looked at on 2026 on 21 Dec.
5. 2025: beats luck. 2026: t 2.3 or more, profit without best 5 days, profit at double slippage.

## More numbers

| # | Without best 5 days, 2025 / 2026 | Double slippage 2026 | Worst day 2025 / 2026 | Deepest fall 2025 / 2026 | Average trade 2025 / 2026 | Same without the AVWAP lines |
|---|---|---|---|---|---|---|
| 1 | +₹1.03 lakh / −₹1.21 lakh | −₹80,067 | −₹18,975 / −₹30,133 | −₹36,215 / −₹1.14 lakh | +₹7,852 / −₹1,111 | −₹709 / −₹1,316 |
| 2 | +₹1.75 lakh / −₹5.46 lakh | −₹3.77 lakh | −₹33,662 / −₹48,406 | −₹49,363 / −₹4.80 lakh | +₹4,849 / −₹4,629 | +₹586 / −₹2,158 |
| 3 | +₹1.73 lakh / −₹4.08 lakh | −₹3.35 lakh | −₹47,048 / −₹63,833 | −₹67,520 / −₹2.81 lakh | +₹3,340 / −₹2,279 | +₹1,275 / −₹1,420 |
| 4 | +₹41,069 / −₹97,605 | +₹89,274 | −₹23,779 / −₹25,278 | −₹26,245 / −₹65,482 | +₹4,318 / +₹1,914 | −₹357 / −₹695 |
| 5 | +₹74,971 / −₹1.26 lakh | −₹46,072 | −₹22,204 / −₹30,133 | −₹36,906 / −₹81,381 | +₹3,576 / +₹399 | −₹918 / −₹694 |

## Month by month (₹ thousand)

| # | Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2025 | +8 | +38 | +16 | +60 | +61 | +33 | +61 | +4 | +7 | +2 | +0 | +32 |
| 1 | 2026 | -11 | -5 | +17 | +47 | -52 | -36 | -0 | -4 | -10 | +17 | -4 | – |
| 2 | 2025 | +49 | -10 | +37 | +70 | +36 | +22 | +20 | -24 | -6 | +46 | +42 | +71 |
| 2 | 2026 | +74 | -11 | -17 | -50 | -72 | +25 | -28 | -30 | -67 | -68 | -82 | – |
| 3 | 2025 | +72 | -30 | -9 | +5 | +179 | +47 | +47 | +36 | +63 | -9 | -28 | +4 |
| 3 | 2026 | +19 | -25 | -10 | +40 | -32 | +15 | -74 | -20 | -132 | +49 | -31 | – |
| 4 | 2025 | +23 | +105 | +25 | +11 | +43 | +31 | -16 | +8 | +1 | +18 | +9 | -4 |
| 4 | 2026 | +35 | +23 | +25 | -2 | +12 | +66 | -18 | +2 | +30 | -24 | -2 | – |
| 5 | 2025 | +9 | +1 | -23 | +99 | +26 | +41 | +110 | +19 | -1 | +16 | +3 | +11 |
| 5 | 2026 | -49 | -1 | +50 | +3 | -66 | +8 | +34 | +49 | -43 | +26 | +21 | – |

## By signal, 2025 (combinations with 40+ trades)

| Signal | Tried | Profitable | Average trade | Average trade without a partner |
|---|---|---|---|---|
| pullback | 2301 | 911 | −₹316 | −₹918 |
| reclaim | 2297 | 543 | −₹1,882 | −₹3,152 |
| failed reclaim | 427 | 195 | −₹217 | −₹981 |
| stretch | 873 | 281 | −₹829 | −₹2,495 |
| pinned (selling) | 91 | 49 | +₹490 | +₹235 |

Best t among buying rules 3.29 (shuffled bar 2.99), among selling rules 2.32 (shuffled bar 3.07).

## Our recorded days (3-24 Dec 2026, 16 days, real bid/ask)

A check of the fills, too few trades to prove anything.

| # | Trades | Net | To 15 Dec: recorded | To 15 Dec: 1-minute history |
|---|---|---|---|---|
| 1 | 3 | −₹550 | 2 trades, +₹2,567 | 2 trades, +₹2,153 |
| 2 | 5 | −₹13,217 | 4 trades, −₹1,033 | 4 trades, −₹4,316 |
| 3 | 6 | −₹34,561 | 4 trades, −₹30,817 | 4 trades, −₹39,727 |
| 4 | 2 | +₹10,807 | 1 trades, −₹894 | 1 trades, −₹2,779 |
| 5 | 6 | +₹22,777 | 4 trades, +₹45,087 | 4 trades, +₹40,899 |

## What this means

- No AVWAP rule is proven. The best rule of the 2025 search (t 3.29) sits just under what the same search finds on shuffled days 1 time in 20 (3.30); a typical shuffled run finds 2.55.
- That best rule is: pullback to the AVWAP from the start of the expiry week, 15-minute candles, EMA 20/50 trend, not on expiry day, hold 60 minutes (67 trades, +₹4.19 lakh in 2025). It did not become a finalist because the same rule on 5-minute candles loses. Its nearest relative (finalist 2, the same without "not expiry day") lost ₹3.24 lakh in 2026. It was not opened on 2026 itself.
- Three of the five finalists lost in 2026. The two WATCH rules made money in both years, but in 2026 both lose without their best 5 days.
- Without a partner every signal loses on average, on every anchor (table below). Following a reclaim is the worst; the pullback is the least bad.
- The exit on a close back across the AVWAP was the least bad exit (average trade −₹364 against −₹800 to −₹1,351 for the others), still negative.
- Selling the straddle when NIFTY is pinned at the day's AVWAP was the only signal with a positive average in 2025 (+₹235 a trade without a partner); its best rule lost ₹2.03 lakh in 2026.
- Limit: the bar (t about 3.3 over one year) catches strong rules only. A weak real edge could be missed.

## Each signal on each anchor, 2025, no partner

All 3 candle sizes and all 5 exits (2 for selling) added together; average trade after costs, 10 lots.

| Signal | Anchor | Versions profitable | Trades | Average trade |
|---|---|---|---|---|
| pullback | today's open | 4 of 15 | 3,365 | −₹779 |
| pullback | yesterday's open | 3 of 15 | 2,285 | −₹1,657 |
| pullback | the week's open | 0 of 15 | 2,298 | −₹2,618 |
| pullback | start of the expiry week | 5 of 15 | 2,077 | −₹605 |
| pullback | today's low / high | 1 of 15 | 3,960 | −₹1,373 |
| pullback | yesterday's low / high | 5 of 15 | 2,688 | −₹121 |
| pullback | the 5-day low / high | 6 of 15 | 2,004 | −₹422 |
| reclaim | today's open | 0 of 15 | 3,207 | −₹2,045 |
| reclaim | yesterday's open | 0 of 15 | 2,726 | −₹4,403 |
| reclaim | the week's open | 2 of 15 | 2,737 | −₹1,328 |
| reclaim | start of the expiry week | 0 of 15 | 2,493 | −₹3,154 |
| reclaim | today's low / high | 0 of 15 | 3,605 | −₹1,375 |
| reclaim | yesterday's low / high | 0 of 15 | 3,152 | −₹4,546 |
| reclaim | the 5-day low / high | 0 of 15 | 2,301 | −₹3,734 |
| failed reclaim | today's open | 4 of 15 | 1,366 | −₹379 |
| failed reclaim | yesterday's open | 8 of 15 | 1,084 | −₹317 |
| failed reclaim | the week's open | 5 of 15 | 1,110 | −₹1,827 |
| failed reclaim | start of the expiry week | 5 of 15 | 966 | −₹1,866 |
| stretch | today's open | 0 of 15 | 3,326 | −₹1,974 |
| stretch | the week's open | 0 of 15 | 2,629 | −₹3,184 |
| stretch | start of the expiry week | 0 of 15 | 1,978 | −₹2,014 |
| pinned (selling) | within 0.05% | 4 of 6 | 573 | +₹383 |
| pinned (selling) | within 0.10% | 3 of 6 | 1,465 | +₹20 |

Best rule of each signal in 2025 (40+ trades): pullback t 3.29, reclaim t 2.62, failed reclaim t 2.38 (the AVWAP from the start of the expiry week, 5-minute candles, not expiry day, same side of the week's AVWAP, hold to 15:10: 40 trades, +₹6.04 lakh), stretch t 2.11, pinned t 2.32. Full output: `research/strategy_finder/results_table_2025_avwap.txt`.

## Rules, exactly

- **The line:** AVWAP = sum(price x volume) / sum(volume) from the anchor minute to now. Price = NIFTY's 1-minute (high + low + close) / 3 from Dhan's candles. Volume = the volume traded that minute in NIFTY options (every strike of Dhan's option history, calls and puts), because the index has no volume and Dhan has no history of expired futures.
- **Anchors:** today's open; yesterday's open; the week's first candle; the first candle after the last expiry; today's low and high so far (used once 30 minutes old); yesterday's low and high; the lowest low and highest high of the 5 days before.
- For the low / high anchors, a pullback call uses the line from the low and a put the line from the high. A reclaim call uses the line from the high and a put the line from the low.
- **Pullback:** the 3 candles before closed above the line, this candle's low comes within 0.02% of it, and it closes above the line and above its open: buy the call. Mirror for the put. First candle of a run only.
- **Reclaim:** the 6 candles before closed below the line, this one closes above: buy the call. Mirror for the put.
- **Failed reclaim:** the candle after a reclaim closes back across the line: trade against the reclaim.
- **Stretch:** first close 2 volume-weighted standard deviations or more from the line: trade back towards it.
- **Pinned:** 6 closes in a row within 0.05% (or 0.10%) of the AVWAP from today's open: sell the ATM straddle, 25% stop on each leg.
- **Partners:** the 12 of the Bollinger search, plus "option volume surge" (5-minute option volume over 1.5 times the average of the 20 candles before) and "same side of the week's AVWAP".
- **Exits:** hold 30 min, hold 60 min, hold to 15:10, 20% trailing stop, or a close back across the AVWAP (for the stretch: reaching it).
- Entries 09:20-14:45 (not from 13:00 on expiry day), everything closed by 15:10, 15-minute pause after an exit, day stop ₹1,000 per lot, options under ₹20 skipped.
- These numbers (3 and 6 candles, 0.02%, 30 minutes, 2 deviations) were set before the search and not tuned.

## Can the test be trusted?

- The AVWAP and its deviation equal a plain sum worked out separately, for six anchors (`test_avwap.py`).
- No signal changes when later prices and volumes are changed; exit lines and partners read finished candles only.
- The pricing is the Bollinger search's, unchanged; its 13 checks still pass.
- On the recorded days to 15 Dec, the recorded bid/ask and the 1-minute history give the same number of trades for all five finalists.
- 2026 was opened once for these finalists, after they were committed (`opened_2026.log`, notes commit 2082b8d).
- Not checked: a futures-volume AVWAP (what chart sites show) may differ a little from this option-volume one.

## Using the tool again

`research/strategy_finder/`: an idea file may now have `prepare()` (its own arrays and exit lines), `compose()` and `mid_key()`; `ideas/avwap.py` is the example. Run `finder.py find NAME`, `check NAME`, `recorded NAME`, `report NAME` with the backend's `.venv`.
2026 has now been used for two ideas (Bollinger, AVWAP): a 2026 pass means less each time.
