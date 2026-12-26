---
name: avwap-strategies-2026-12-27
description: AV1-AV5, the AVWAP paper strategies and their own page (built 27 Dec 2026; on the server since 27 Dec 2026)
metadata:
  type: project
---

# AV1-AV5: AVWAP strategies (paper only), 27 Dec 2026

The user asked for AVWAP strategies of my own design and a backtest; the search found no edge
(`avwap-finder-2026-12.md`), and the user then said "yes build them as paper only strategies". These are the
search's five finalists, built to be watched. **Never live unasked.**

**Status: committed and pushed (backend b9dac9d on Working-BRANCH_v1, website afeb576 on main). Deployed to the server 27 Dec 2026 01:46 IST after the user's yes (server tests 1,437 passed), backend restarted; first trading day Mon 28 Dec.**

## Rules (judged once, on the first 30 s check after the candle closes)

AVWAP = average price since an anchor, each minute weighted by the option volume traded in it (rise of the day's
volume of every strike within 500 points of NIFTY, calls and puts). Week line = from the first candle after the
last expiry; day line = from 09:15.

| | Entry | Exit |
|---|---|---|
| AV1 Morning Reclaim | 3-min, week line: 6 closes below, then a close above (mirror: PE); short trend agrees; candle closes by 11:00 | 30 minutes |
| AV2 Week Pullback | 15-min, week line: 3 closes above, low within 0.02% of the line, close above it and its open (mirror: PE); short trend agrees | 60 minutes |
| AV3 Pinned Straddle | 3-min, day line: 6 closes within 0.10%, ADX 14 under 20; candle closes 11:00-13:30: SELL the ATM call and put | 25% stop per leg, rest 15:10 |
| AV4 Stretch Fade | 5-min, day line (30+ minutes old): first close 2 deviations out, trade back; ADX over 25; IV skew agrees (under 0.3185 for a put, over 1.4993 for a call) | 30 minutes |
| AV5 Week Reclaim | AV1 at any time | 30 minutes |

All: trades 09:20-14:45 (before 13:00 on expiry day), closed 15:10, 15-minute pause, day stop Rs 1,000 a lot,
bought options under Rs 20 skipped. Bought options have no stop and no target (as searched).

## Code

- Backend: `app/modules/strategies/avwap.py` (rules + header), config `AV_*`, `AV_RULES` and 5 registry entries with
  `group="avwap"`, engine `_detect_av1.._av5`, `_load_minute_candles` (1-minute NIFTY candles from the store), exit
  dispatch, replay DETECTORS + `minute_candles` (from recorded ticks), service `_rules` + `lines` on
  `GET /api/v1/strategies/group/avwap`. AV3 is in `S6_FAMILY_IDS` / `STRADDLE_SELLER_IDS` and uses E1's functions.
  Tests `tests/test_avwap.py` (29); suite 1,438 passed. Five old tests changed by one line (they pin lists).
- Frontend: `/avwap` page (the lines now, each rule's last judgement, NIFTY chart with buys and sales, cards, trades),
  nav item "AVWAP", signal labels. The chart does not draw the AVWAP lines (the website has no option volume).
  Page checked in a scratch copy against a stub backend fed by the real engine's answer for 9 Dec.

## What the live engine needs (and when it does not trade)

- Today's prices: the store's 1-minute NIFTY candles. Today's volume: the chains; after a restart, today's recording.
- Earlier days of the expiry week: prices from the NIFTY history, volume from that day's recording
  (`snapshots-DATE.jsonl`). A day of the week with no recording, under 300 minutes of volume, or not in the NIFTY
  history in full = no week line that day: AV1, AV2, AV5 do not trade (the page says why). AV3 and AV4 are not affected.
- **Mon 28 and Tue 29 Dec 2026: no week line** (the recording of 23 Dec has 147 snapshots). AV1, AV2, AV5 start
  Wed 30 Dec, when a new expiry week begins.
- Trend and ADX need the earlier days' 5-minute candles from the NIFTY history (as the B strategies).

## The built strategies against the search (`research/avwap_strategies_2026-12-27/`)

`history.py`: the real engine and the built code on every day of 2025 and 2026 (Dhan's NIFTY candles + option
history). `compare.py`: against the search's own trades.

| | 2025 search | 2025 built | same entry | 2026 Jan-Nov search | 2026 built | same entry |
|---|---|---|---|---|---|---|
| AV1 | 41, +3.22 lakh | 41, +3.16 lakh | 40 | 37, -41,105 | 36, -37,537 | 36 |
| AV2 | 73, +3.54 lakh | 74, +3.35 lakh | 72 | 70, -3.24 lakh | 69, -3.33 lakh | 68 |
| AV3 | 113, +3.77 lakh | 115, +3.90 lakh | 112 | 89, -2.03 lakh | 88, -29,884 | 87 |
| AV4 | 59, +2.55 lakh | 60, +2.82 lakh | 57 | 77, +1.47 lakh | 76, +1.21 lakh | 75 |
| AV5 | 87, +3.11 lakh | 86, +3.22 lakh | 83 | 80, +31,934 | 78, +39,140 | 76 |

- Trend and ADX equal the search's to 0.1 on the days looked at (`why.py`).
- AV3 in 2026: the same 87 trades make -1.97 lakh in the search and -36,000 as built. The difference is the stop
  fill: the search trips a leg on the minute's high and buys back at the next minute's close; the engine checks the
  last price twice a minute and buys back at the ask then. Neither is proof; the search's is the stricter one.
- Two things were changed after the first comparison to match the search: on the first day of a week the candles
  before today's are the old week's with the old week's line (before: 18 AV2 trades of 2025 were missing), and the
  IV skew is read from the chain of a minute before (before: 9 of 59 AV4 trades differed).

As built, whole years (10 lots, after charges and slippage; 2026 to 24 Dec):

```
2025: 247 days
                       trades   won         net per trade     t months up  w/o best 5  worst day deepest fall
AV1_MORNING_RECLAIM        41   61%     315,952     7,706   2.6     11/12      96,598    -18,975       36,221
AV2_WEEK_PULLBACK          74   53%     334,510     4,520   2.4      9/12     155,526    -33,658       71,534
AV3_PINNED_STRADDLE       115   65%     390,268     3,394   2.3      7/12     178,811    -46,431       72,764
AV4_STRETCH_FADE           60   58%     281,590     4,693   2.3     10/12      63,763    -23,778       23,778
AV5_WEEK_RECLAIM           86   52%     321,882     3,743   2.1      9/12      85,768    -22,201       36,997
all                       376   58%   1,644,202     4,373   4.6     12/12   1,151,855    -57,497       96,393

2026: 242 days
AV1_MORNING_RECLAIM        39   46%     -39,240    -1,006  -0.5      3/12    -122,568    -30,134      113,764
AV2_WEEK_PULLBACK          74   38%    -348,623    -4,711  -1.9      2/12    -570,128    -48,408      488,387
AV3_PINNED_STRADDLE        95   53%     -69,577      -732  -0.4      4/12    -256,905    -55,866      245,343
AV4_STRETCH_FADE           77   49%     118,256     1,536   0.8      7/12    -126,722    -25,279       65,518
AV5_WEEK_RECLAIM           85   48%      60,730       714   0.5      8/12    -117,446    -34,981       76,438
all                       370   47%    -278,454      -753  -0.8      4/12    -661,236   -101,118      516,128
```

**2025 is the year the rules were chosen on, so its profit is selection, not evidence. 2026 is the test: the five
together lose 2.78 lakh, and none is positive without its best 5 days.** AV1 and AV5 hold the same trade in the morning.

## Recorded days through the live data path (`recorded.py`, 7-24 Dec, 12 days replayed)

Recorded chains (volume, bid / ask), 1-minute candles built from the recorded ticks, earlier days from recordings +
NIFTY history: 14 trades, -76,062 (AV1 2, AV2 3, AV3 4, AV4 1, AV5 4). The entries are those the search found on its
recorded-days check. 7 and 8 Dec had no week line (no recording of 4 Dec on the server), 24 Dec neither (23 Dec).
22 and 23 Dec were not replayed (478 and 147 snapshots).
