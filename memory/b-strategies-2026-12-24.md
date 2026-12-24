---
name: b-strategies-2026-12-24
description: B1-B9, the Bollinger Bands paper strategies and their own page (built 24 Dec 2026; not committed or deployed yet)
metadata:
  type: project
---

# B1-B9: Bollinger Bands strategies (paper only), 24 Dec 2026

The user asked for a new group "Bollinger Bands strategies" (B1, B2, ...) with its own tab, paper trading every day,
nothing existing changed. Asked right after the finder found no Bollinger edge (`bollinger-finder-2026-12.md`):
these are the published rules, built to be watched. **Never live unasked.**

**Status: committed (backend 0f60ee9 on Working-BRANCH_v1, website 5e4ee6c on main). Backend deploy planned for 24 Dec after 15:36 IST (see server-gcp.md for whether it happened).**

## Rules (5-minute NIFTY candles, bands 20 / 2 SD as the NIFTY 50 page; judged once when a candle closes)

| | Entry | Exit |
|---|---|---|
| B1 Squeeze Breakout | band width lowest of 125 candles on one of the 6 before; first close outside | close across the middle band |
| B2 Band Walk | second close in a row outside, middle band moving that way over 3 candles | close across the middle band |
| B3 Band Re-entry | close outside, next close back inside | NIFTY at the middle band; stop = low/high of the two candles |
| B4 Double Bands | close into the 1-2 SD zone after a close between the 1 SD bands | close back inside the 1 SD band |
| B5 Band + RSI | band touch with RSI 14 <= 30 / >= 70, then within 3 candles a close past that candle's high / low | middle band; stop = low/high since the touch |
| B6 W-Bottom / M-Top | in 30 candles: low outside, bounce to the middle band, second low inside (gives back half the bounce), first close above the bounce | outer band; stop = second low |
| B7 Middle Pullback | middle band rising 5 candles, upper-band close in the last 12, no close under the middle since; dip to the middle, close above it and its open | outer band, or close across the middle, or the candle's low |
| B8 Breakout + OI Flow | first close outside + 15-min writers' flow >= 3% that way (as S13) | close across the middle band |
| B9 Fade at OI Wall | B3 + a top-3 put-OI strike below (call above) within 25 pts of the low (high) | as B3 |

All: ATM CE/PE, buys 09:30-14:45, sold 15:10, safety stop 30% of the premium (also on ticks), 15-minute pause, day stop
Rs 1,000 a lot, options under Rs 20 skipped, target trades need 10 points of room. A signal is taken only on the first
check within 90 s of the close, and only on a candle from the store (not one rebuilt from snapshots).

## Code

- Backend: `app/modules/strategies/b_bands.py` (rules + header), config `B_*` and 9 registry entries with `group="bollinger"`,
  engine `_detect_b1.._b9` + exit dispatch + tick stop, replay DETECTORS, service `get_group` + `_rules`,
  `GET /api/v1/strategies/group/bollinger[?date=]`. `StrategyInfo.group`: grouped strategies are not on the Strategies page
  and not in its totals (`combined_trades`, `get_overview`). Tests `tests/test_b_bands.py` (63); suite 1,296 passed.
  Three old tests changed by one line (they pin the Strategies page's list).
- Candles: earlier days from the NIFTY history (up to 4 full days, newest = last trading day), today from the engine's
  5-minute store candles, kept all day (the store gives only 40).
- Frontend: `/bollinger` page (bands now, NIFTY chart on 5m with bands and every buy / sale, cards, trades), nav item,
  `NiftyWorkspace` got optional `exits`, `initialTf`, `initialStudies`. Page checked in a scratch copy against a stub backend.

## Recorded days through the real engine (3-21 Dec, 13 days, 10 lots, after charges) — `research/b_strategies_2026-12-24/`

| | Trades | Won | Net |
|---|---|---|---|
| B1 | 3 | 0% | -37,697 |
| B2 | 10 | 20% | -78,146 |
| B3 | 24 | 42% | +53,814 |
| B4 | 25 | 16% | -1,66,925 |
| B5 | 9 | 67% | +52,531 |
| B6 | 2 | 0% | -38,341 |
| B7 | 3 | 33% | -12,010 |
| B8 | 8 | 12% | -80,682 |
| B9 | 13 | 54% | +78,135 |
| all | 97 | 32% | -2,29,323 |

13 days prove nothing either way. All 97 trades re-derived from the raw candle file and snapshots with separate code
(`check.py`): entry rule, timing, strike and exit rule agree (B6 / B7 entries and the option-chain part of B8 / B9 not re-derived).
At 10 lots one losing trade often reaches the day stop (Rs 10,000), so a reversal strategy can be done for the day after one loss.

## Backtest on 2025 and 2026, as built (24 Dec, the user asked) — `history.py`, `report.py`, `check_history.py`

The real engine and the built code on every day: 482 days on Dhan's NIFTY candles + 1-minute option history (to 15 Dec 2026),
16-21 Dec from our own recordings. 10 lots, after charges and 0.5% slippage a side, day stop Rs 1,000 a lot. Nothing was tuned.

**Verdict: no edge. All nine lose in 2025 (-35.69 lakh together, 1 of 12 months up) and the group loses in 2026 (-16.64 lakh, 4 of 12 up).**
Only B6, B7 and B8 are positive in 2026 (+29k, +50k, +2.16 lakh); all three lost in 2025, their 2026 t is 0.5-0.6, and all three
lose in 2026 without their best 5 days. Adding the nine together overstates it: B3 and B9 (and B1, B2, B8) often hold the same trade.

- Costs decide 2026: before charges and slippage the group made +7.97 lakh, after them -16.64 lakh. In 2025 it lost before costs too (-14.86 lakh).
- Against the recordings (9 shared days): 66 of 70 recorded trades are in the history test, all 66 with the same exit reason.
- Independent check: all 4,620 history trades agree on timing, strike, buy and sell price, net and exit rule; entry rule re-derived for
  4,351 (not B6, B7; for B8 / B9 without the OI part). Of 6,991 B1-B4 signals every one is a trade or was blocked by a rule; 3 B1
  signals after the Diwali sessions were skipped because fewer than 145 candles were joined (as designed).
- The day stop blocked 1,329 of those signals: at 10 lots one loss often ends the day.

```
2025: 247 days
                       trades   won          net per trade  avg win avg loss     t months up  w/o best 5  worst day deepest fall before costs*
B1_SQUEEZE_BREAKOUT        72   19%     -240,853    -3,345  +17,783   -8,445  -2.3      2/12    -377,950    -18,169     -275,711      -179,593
B2_BAND_WALK              252   28%     -752,490    -2,986  +20,688  -12,273  -2.3      3/12  -1,207,521    -41,526     -804,624      -526,027
B3_BAND_REENTRY           508   37%     -730,491    -1,438   +9,852   -8,127  -2.8      3/12  -1,010,004    -44,624     -844,956      -292,108
B4_DOUBLE_BANDS           728   23%     -494,080      -679  +14,470   -5,118  -1.5      2/12    -928,289    -39,899     -719,018      +151,158
B5_BAND_RSI               152   42%     -243,188    -1,600  +12,208  -11,642  -1.4      5/12    -411,997    -44,624     -305,468      -101,571
B6_W_BOTTOM_M_TOP          20   65%      -32,921    -1,646   +5,120  -14,212  -0.6      6/12     -84,454    -41,114      -67,160       -13,012
B7_MIDDLE_PULLBACK        113   34%      -76,194      -674  +10,275   -6,222  -0.8      5/12    -187,794    -19,497     -152,044       +21,409
B8_BREAKOUT_OI_FLOW       232   25%     -614,798    -2,650  +24,673  -11,968  -1.7      1/12  -1,160,497    -45,831     -709,112      -405,469
B9_BAND_WALL_FADE         290   37%     -384,157    -1,325  +10,879   -8,355  -1.9      2/12    -580,028    -44,624     -476,093      -140,790
all                      2367   30%   -3,569,174    -1,508  +13,650   -8,121  -3.9      1/12  -4,685,815   -167,376   -3,887,428    -1,486,003

2026 (1 Jan - 21 Dec): 239 days
                       trades   won          net per trade  avg win avg loss     t months up  w/o best 5  worst day deepest fall before costs*
B1_SQUEEZE_BREAKOUT        79   22%      -85,675    -1,084  +34,278  -10,781  -0.3      4/12    -504,820    -28,646     -319,065        +3,016
B2_BAND_WALK              223   30%     -298,050    -1,337  +27,561  -13,748  -0.8      3/12    -809,758    -43,278     -374,919       -54,563
B3_BAND_REENTRY           480   36%     -440,931      -919  +11,900   -8,208  -1.7      4/12    -724,465    -26,652     -592,910       +81,059
B4_DOUBLE_BANDS           658   23%     -666,819    -1,013  +14,544   -5,687  -2.1      4/12  -1,092,063    -28,336     -910,012       +20,283
B5_BAND_RSI               176   48%      -97,409      -553  +11,789  -12,082  -0.5      4/12    -306,756    -30,959     -243,630      +102,382
B6_W_BOTTOM_M_TOP          24   71%      +29,157    +1,215   +7,996  -15,255   0.5      6/12     -48,681    -25,527      -49,898       +59,858
B7_MIDDLE_PULLBACK        104   37%      +50,446      +485  +11,370   -5,782   0.5      5/12    -100,408    -17,861     -146,413      +167,853
B8_BREAKOUT_OI_FLOW       241   33%     +215,749      +895  +28,361  -12,499   0.6      6/12    -251,710    -37,943     -248,746      +479,121
B9_BAND_WALL_FADE         295   36%     -370,280    -1,255  +11,418   -8,259  -1.7      5/12    -636,602    -26,652     -612,141       -61,545
all                      2280   32%   -1,663,813      -730  +15,967   -8,657  -1.6      4/12  -2,948,936   -126,698   -2,034,012      +797,465

2025 month by month, net rupees
                 B1        B2        B3        B4        B5        B6        B7        B8        B9         all  trades   won
2025-01     -57,941   -71,567    +2,256   -19,854   +40,509   +12,415   -29,146   -96,614    -6,679    -226,621     209   35%
2025-02     -62,699  -176,465  -149,860  -151,716   -56,718   -18,427   +44,882  -151,300   -41,626    -763,930     155   25%
2025-03     -25,687   -91,577   +65,821  +105,206   +70,183    +5,983   -58,435  -243,981   +41,782    -130,705     203   34%
2025-04      -8,628  +198,579  -113,252   -29,851  -137,349   -12,431   -25,416  +359,274   -21,932    +208,995     139   32%
2025-05     -30,312  -196,059   -90,324   -56,401   +38,251   -42,285   -30,101  -104,345   -68,680    -580,254     179   29%
2025-06     -16,444  -178,378   -54,059   -25,506    +4,352   +12,420    +3,731  -128,088   -36,084    -418,056     193   29%
2025-07     +27,886   +64,189   -68,518  -142,893   -42,810        +0   +17,233   -61,970   -44,445    -251,329     251   32%
2025-08     -38,574   -80,479   +53,343  -187,778   +42,287    +4,173    -3,420   -71,352   +30,285    -251,514     176   32%
2025-09      -9,288  -104,962   -44,431   -21,026   -16,844   -12,174    -2,093   -12,760   -60,237    -283,814     230   27%
2025-10     -12,185   -59,148   -83,557   +88,955   -86,851   +15,063   -11,729   -37,205   -14,770    -201,428     216   32%
2025-11     +10,984    +8,824  -179,708   -19,814   -75,492    +2,341   +10,164   -10,827  -126,847    -380,374     188   29%
2025-12     -17,964   -65,448   -68,202   -33,403   -22,707        +0    +8,136   -55,631   -34,924    -290,144     228   27%
total      -240,853  -752,490  -730,491  -494,080  -243,188   -32,921   -76,194  -614,798  -384,157  -3,569,174    2367   30%
months +          2         3         3         2         5         6         5         1         2           1

2026 month by month, net rupees
                 B1        B2        B3        B4        B5        B6        B7        B8        B9         all  trades   won
2026-01     +35,725   -24,302   -42,708   +22,971   +14,399   +10,896   -26,158  +175,643   -57,476    +108,990     198   34%
2026-02     -35,030  -187,484  -115,833  -165,542   -58,120        +0   +11,529   -68,181  -169,162    -787,823     214   25%
2026-03     +47,821   -83,024   -38,848  -191,756   -62,808   +21,956  +104,107   +94,773  -130,218    -237,998     156   31%
2026-04    +120,817  +240,358  -215,596   -95,181    -9,998   +15,522    +5,569   -39,508  -107,131     -85,148     156   28%
2026-05     -43,201   +75,035   +31,951  -197,543   +26,935    -1,621   +58,143  +157,885   +16,093    +123,676     176   35%
2026-06    -109,944   -93,554   +48,856   -56,969   -31,662        +0   +11,182   -22,395   +12,554    -241,932     214   36%
2026-07     +37,630   -79,873      +952   -90,997   +64,605    -6,925   -35,743    -5,679   -21,463    -137,492     249   29%
2026-08     -15,167   -17,333   -75,448   +54,841   -53,129   +15,254    -8,940   +71,834   -58,732     -86,818     208   29%
2026-09     -39,356  -142,423   -55,726   +55,712   -10,375    +2,282    -9,176  -141,928   -41,388    -382,378     209   33%
2026-10     -33,118  +156,284   -36,683  -127,963   -19,489   +21,691   -42,440  +192,195   +38,692    +149,168     187   34%
2026-11     -19,367   -43,478   -90,170  +299,938   -44,689    -4,920    -5,616   +10,296   +13,558    +115,551     191   39%
2026-12     -32,484   -98,257  +148,321  -174,331   +86,922   -44,978   -12,010  -209,186  +134,393    -201,610     122   35%
total       -85,675  -298,050  -440,931  -666,819   -97,409   +29,157   +50,446  +215,749  -370,280  -1,663,813    2280   32%
months +          4         3         4         4         4         6         5         6         5           4

2026 month by month, trades
2026-01           6        18        40        57        17         7         8        18        27
2026-02           9        23        43        63        17         0        12        20        27
2026-03           5        17        29        46        11         2        11        18        17
2026-04           6        19        32        44        14         2         4        17        18
2026-05           5        17        38        42        18         1         7        22        26
2026-06           9        20        51        53        15         0        10        23        33
2026-07          14        20        54        75        12         3        15        26        30
2026-08           5        21        41        79        15         1         4        19        23
2026-09           6        21        44        68        13         1         9        23        24
2026-10           6        18        39        52        13         3         9        21        26
2026-11           5        18        36        49        18         2        12        22        29
2026-12           3        11        33        30        13         2         3        12        15

16-21 Dec from our recordings: {'B1': (1, -8739), 'B2': (2, -34170), 'B3': (6, 3688), 'B4': (7, -44722), 'B5': (3, 4462), 'B6': (0, 0), 'B7': (3, -12010), 'B8': (3, -32210), 'B9': (2, 15094)}
* before costs = the same trades without charges and slippage
```
