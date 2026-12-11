---
name: session-2026-12-11-market
description: 11 Dec 2026, first live day of S8_ADAPTIVE (10 lots): live net +29,485 on 5 trades (3 sold by hand); V2 on paper −15,494; NIFTY +370 trend-up day
---

# 11 Dec 2026: first live day of S8_ADAPTIVE

**Live (S8, 10 lots = 650 qty): 5 trades, gross +31,015, net +29,485 (server day report). No halt, no rejected or failed order, day stop never near.**

| Entry | Option | Bought | Sold | How | Gross ₹ | Algo's own exit (paper) |
|---|---|---|---|---|---|---|
| 11:21 | 25650 CE (quiet fade) | 165.09 | 165.01 11:26 | algo, wall collapse | −49 | same |
| 11:47 | 25700 CE (fade) | 158.01 | 162.00 11:53 | user's sell order (rule 8 hand-over at the 11:53 signal) | +2,590 | 158.98 at 11:53 (user +1,960 better) |
| 12:33 | 25800 CE (fade) | 141.40 | 171.00 12:45 | user by hand | +19,240 | 180.49 at 12:47 (≈ +6,170 more) |
| 13:02 | 25850 CE (fade) | 170.51 | 180.00 13:13 | user by hand | +6,168 | 185.39 at 13:15 (≈ +3,500 more) |
| 13:52 | 25850 CE (quiet fade) | 165.78 | 170.50 13:56 | algo, wall collapse | +3,065 | same |

- Hand sales vs the algo's exits (paper prices): net about −7,700 for the day (one better, two earlier than the algo).
- Live fills were better than the paper model on the algo's own exits (trade 1: live −49, paper −1,462).

**Market:** NIFTY O 25,576 · L 25,566 (09:15) · H 25,949 · C 25,946, +370; dip 09:45→11:19 (25,711 → 25,644), then a steady rally from 12:00 (25,691 → 25,868 at 13:00 → 25,944). VIX 14.7–15.4.

**Paper (10 lots):** S8 +32,601 (5 trades, 3 wins) · V4 +24,971 (6, 4 wins; its 12:33 and 13:02 trades were S8's) · S3 +2,687 · S6 −4,503 · V3 −12,645 🛑 · S1 / V2 / V5 −15,494 🛑 each (three CE fades into the morning dip: 10:30 −2,048, 10:46 −4,868, 11:05 −7,754).
- S8 skipped all three V2 losers: 10:30-10:40 "NIFTY moved 50-75 points against the trade in 30 min"; 11:05 regime TREND_DOWN → PE only. V2 live at yesterday's 20 lots would have been about −31k: the switch to S8 was worth about +60k on the day.
- S8's label flipped RANGE ↔ TREND several times in the morning (confirmation rule off); no trade was affected.

**Other:** one Telegram poll ReadError (harmless); the laptop dashboard tunnel dropped once at ~13:00 (laptop only; replaced by a keep-alive reconnect loop). Server day report written 15:35.

**One day only.** S8's two big winners were the same entries as V4; the day's gain came from skipping the morning losers and buying CEs into an afternoon rally. Next: Dhan token expires 12 Dec 03:32 → paste before Mon 14 Dec 09:05. **Tue 15 Dec is expiry: S8's momentum playbook will trade LIVE at 5 lots (09:45-12:30)** for the first time.
