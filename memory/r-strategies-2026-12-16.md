# R strategies: new ideas from 2025, one test on 2026 (16 Dec 2026)

The user asked for completely new strategies (names R1, R2, ...), found on 2025, tested on 2026, and started on paper ONLY if the test looks good. Live S8 stays on (user's decision, 16 Dec).
Code and outputs: research/r_strategies_2026-12-16 (bench.py, sim.py, explore*.py, ideas3.py, refine.py, frozen.py = rules + pass mark). Rules and pass mark committed as e539601 BEFORE 2026 was opened. After that only a data fill for 3 days with 2-4 missing first minutes changed. 650 quantity, 0.5% slippage per leg and side, charges included.

2025 findings: NIFTY's direction inside the day is close to random (gap, first 15/30/60 min, volume, OI, IV: no steady signal; slight trend 11:00-13:15 with VWAP + day range); buying options loses in almost every version; option sellers were paid.

| Rule | 2025 net / PF / t | 2026 net / PF / t | 2026 neighbours positive | Pass? |
|---|---|---|---|---|
| R1 expiry eve condor (15:20 to 10:45 expiry day) | +338k / 7.75 / +5.0 | +124k / 1.35 / +0.7 | 100% | NO: 2 of 4 quarters, t < 1 |
| R2 fade the 2-week run | +725k / 1.67 / +2.3 | -276k / 0.87 / -0.7 | 0% | NO |
| R3 morning range condor, 20% stop | +844k / 1.96 / +3.7 | +209k / 1.18 / +1.0 | 65% | NO: PF, double slippage -42k, neighbours |
| R4 midday trend spread | +408k / 1.27 / +1.4 | -22k / 0.99 / -0.1 | 25% | NO |
| R5 calm-day fly | +157k / 1.57 / +1.4 | +1k / 1.00 / 0.0 | 26% | NO |
| R6 hold 4 days to expiry | +785k / 2.00 / +1.9 | -350k / 0.68 / -1.0 | 11% | NO |

None passed. R1 is the near miss (all 36 neighbour settings positive in both years; 20 of 24 months positive) but a gap can cost most of the covered width: 2 Feb 2026 -125k on 10 lots. R3 is positive in both years but thin.
2026 is now used: do not tune on it and call the result a test. Clean tests left: earlier years (Dhan offers 5 years) or paper going forward.
The paper engine has no overnight or general multi-leg trades (only S6 sells, same day), so R1/R3 need an engine addition.

## 2022–2024 test (17 Dec, results_2022_2024.txt; pass mark committed in 9d3a5cd before the download): R1 and R3 NOT PASSED
734 days (3 failed to download: 2022-02-08, 2023-01-23, 2024-01-11; marked missing in the calendar, rules unchanged).
- R1: +109k on 155 trades, PF 1.15, 8/12 quarters, double slippage +83k, neighbours 69%, t +0.5; worst −99k (23 Feb 2022, the eve of the Ukraine invasion expiry). 2022 −43k, 2023 +41k, 2024 +112k.
- R3: +411k on 718 trades, PF 1.14, 7/12 quarters, double slippage −19k, neighbours 94%, t +1.2. Positive in every year 2022–2026, but too thin to survive worse fills.
- Information only: R2 −659k, R4 +698k (PF 1.13, t 1.3; it failed 2026), R5 −200k, R6 −136k.
All five years are now used. A further idea needs its own split (find on some years, confirm on others) or forward paper.
