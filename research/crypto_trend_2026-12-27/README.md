# BTC and ETH daily trend following: backtest

Separate from NAlgo. No live orders, no API keys. The money would be a US resident's own, on Binance.US (spot only).

## Plan (written before any result was seen, 27 Dec 2026)

- **Data:** Binance spot daily candles (UTC), BTCUSDT and ETHUSDT, 17 Aug 2017 to 26 Dec 2026, checksums verified.
- **Idea:** hold the coin in an uptrend, hold cash otherwise. No shorting, no borrowing.
- **Timing:** signal from a finished daily candle, trade at the next day's open.
- **Costs:** 0.15% per side (0.10% fee + 0.05% slippage). Cash earns nothing.
- **Money:** $10,000, half per coin, no moving money between coins.
- **16 rules, all listed here:**
  - close above its N-day average: N = 20, 50, 100, 150, 200
  - close above the close N days ago: N = 30, 60, 90, 120, 180
  - buy at an N-day high close, sell at an N/2-day low close: N = 20, 50, 100
  - short average above long average: 10/50, 20/100, 50/200
- **Choosing:** 1 Apr 2018 to 31 Dec 2021 only. The one rule with the best Sharpe ratio on BTC + ETH together.
- **Checking:** 1 Jan 2022 to 26 Dec 2026, opened once, for the chosen rule.
- **US tax (assumed):** 24% on trades held up to a year, 15% on longer ones, losses reduce gains and carry forward, tax taken at year end. No state tax. Holding pays 15% when sold at the end.

## Pass mark (all four, on the checking years)

1. More money than holding the same two coins, after costs and tax.
2. Better Sharpe ratio and smaller worst fall than holding.
3. Luck test: fewer than 5% of time-shifted copies of the same trades do as well.
4. At least 12 of the 16 rules also have a better Sharpe ratio than holding (so the result does not hang on one number).

## Result (27 Dec 2026): does not pass

Chosen on 2018-2021: `high20` (buy at a 20-day high close, sell at a 10-day low close).

| Checking years, BTC + ETH, after costs and tax | Rule | Holding |
|---|---|---|
| $10,000 became | $12,994 | $7,464 |
| A year | 5.4% | -5.7% |
| Sharpe | 0.32 | 0.17 |
| Worst fall | -38.5% | -68.9% |

| Pass mark | Result |
|---|---|
| 1. More money than holding | yes |
| 2. Better Sharpe, smaller worst fall | yes |
| 3. Luck test under 5% | **no, 12.4%** |
| 4. At least 12 of 16 rules beat holding on Sharpe | yes, 15 |

- The profit comes from a few trades: without the best 3 of 84, $10,000 becomes $7,674 (before tax).
- 500 days below its earlier high; the last high was 13 Aug 2025.
- On Binance.US's own prices the rule makes $11,732 after tax (3.3% a year): one extra trade from tiny price differences.
- ETH alone lost a little (-1.1% a year after tax). One day late cuts the result to 3.1% a year before tax.
- All 16 rules mixed equally: $17,695 before tax, worst fall -28.3%, luck test 4.1%. This was thought of after seeing the check, so it is a lead for paper trading, not proof.

## Files

- `download.py RAW_DIR data`: candles with checksums. `test_backtest.py`: five tests.
- `backtest.py find`, `backtest.py check high20`, `extra.py` (needs the internet for Binance.US). Run all with `python -I`.
- Outputs: `results_find.txt`, `results_check.txt`, `results_extra.txt`.

## Limits

- Tax is a simple model with assumed rates; no state tax. Not tax advice.
- Falls are measured on daily closes. Cash earns nothing.
- Only two coins, both known winners today, so even the holding numbers are flattering.
