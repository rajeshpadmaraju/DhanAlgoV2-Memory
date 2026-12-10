# Day-wise trades of every strategy

Replay of the 8 recorded days with the rules as they stand on 11 Dec 2026: 10 paper lots per trade (S8's expiry-morning trades 5), day stop ₹1,000 per lot (S7 expiry scalp ₹2,000), recorded ticks used on 3-10 Dec. Net = after charges. These are replays, not what ran live on those days: V3, V4, V5, S7 and S8 were built later and tuned on these same days. 🛑 = the strategy's day stop was reached by that trade (no new trade after it).

## Net per day

| Day | S1 | V2 | V3 | V4 | V5 | S2 | S3 | S4 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 Dec | +94 | +94 | +217 | +4,189 | +173 | – | – | – | – | +33,969 | +22,718 |
| 02 Dec | +991 | +18,970 | +22,428 | +247 | +13,494 | – | – | – | +8,722 | – | -2,352 |
| 03 Dec | +33,291 | +23,546 | +36,820 | +29,517 | +6,458 | – | – | – | +6,689 | – | +16,797 |
| 04 Dec | -11,118 🛑 | +19,039 | +48,985 | +41,004 | +14,702 | – | – | +3,282 | +15,757 | – | +18,936 |
| 07 Dec | -1,668 | +12,320 | +7,980 | +18,064 | +4,668 | – | – | – | – | – | +8,459 |
| 08 Dec | -11,834 🛑 | -2,050 | -714 | -13,820 🛑 | +1,778 | – | -5,034 | – | – | +52,482 | +26,146 |
| 09 Dec | -7,912 | -10,591 🛑 | -2,961 | -1,580 | -10,026 🛑 | – | – | – | +9,070 | – | -1,580 |
| 10 Dec | -10,025 🛑 | -15,224 🛑 | -15,224 🛑 | -5,829 | -13,662 🛑 | – | – | – | -3,601 | – | +2,554 |
| **Total** | **-8,182** | **+46,105** | **+97,531** | **+71,793** | **+17,584** | – | **-5,034** | **+3,282** | **+36,638** | **+86,451** | **+91,678** |
| Trades | 49 | 45 | 47 | 29 | 51 | 0 | 2 | 1 | 5 | 7 | 29 |

## 1 Dec 2026 (expiry day; recording only 10:41-12:17)

### S1 Wall Fade v1 (frozen original): 3 trade(s), 2 won, net +94

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:35 | 25950 CE | 10 | 54.40 | 10:51:43 | 46.91 | Wall collapsed | -4,990 | -4,990 |
| 11:06:55 | 25900 CE | 10 | 65.00 | 11:14:01 | 67.71 | Wall collapsed | +1,611 | -3,379 |
| 11:29:15 | 25850 CE | 10 | 64.52 | 11:45:30 | 70.10 | Wall collapsed | +3,473 | +94 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 3 trade(s), 2 won, net +94

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:35 | 25950 CE | 10 | 54.40 | 10:51:43 | 46.91 | Wall collapsed | -4,990 | -4,990 |
| 11:06:55 | 25900 CE | 10 | 65.00 | 11:14:01 | 67.71 | Wall collapsed | +1,611 | -3,379 |
| 11:29:15 | 25850 CE | 10 | 64.52 | 11:45:30 | 70.10 | Wall collapsed | +3,473 | +94 |

### V3 (V2 entries, new exits): 3 trade(s), 2 won, net +217

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:35 | 25950 CE | 10 | 54.40 | 10:51:43 | 46.91 | Wall collapsed | -4,990 | -4,990 |
| 11:06:55 | 25900 CE | 10 | 65.00 | 11:14:32 | 70.09 | Sold higher (limit) | +3,155 | -1,835 |
| 11:29:15 | 25850 CE | 10 | 64.52 | 11:46:01 | 67.91 | Winner turned: stop | +2,053 | +217 |

### V4 (V2 + two entry rules): 2 trade(s), 1 won, net +4,189

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 11:13:31 | 25900 PE | 10 | 50.22 | 11:22:09 | 65.82 | Wall collapsed | +9,996 | +9,996 |
| 11:39:25 | 25900 CE | 10 | 53.97 | 11:45:30 | 45.22 | Wall collapsed | -5,807 | +4,189 |

### V5 (V2 + 4.9% limit target): 4 trade(s), 3 won, net +173

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:35 | 25950 CE | 10 | 54.40 | 10:51:43 | 46.91 | Wall collapsed | -4,990 | -4,990 |
| 11:06:55 | 25900 CE | 10 | 65.00 | 11:12:30 | 68.20 | +4.9% target (limit) | +1,929 | -3,062 |
| 11:28:45 | 25850 CE | 10 | 65.07 | 11:31:18 | 68.30 | +4.9% target (limit) | +1,948 | -1,114 |
| 11:46:31 | 25900 CE | 10 | 43.89 | 11:49:34 | 46.05 | +4.9% target (limit) | +1,286 | +173 |

### S7 Expiry Scalp: 3 trade(s), 1 won, net +33,969

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 11:03:23 | 25900 PE | 10 | 67.01 | 11:12:30 | 51.69 | Premium stop | -10,089 | -10,089 |
| 11:26:43 | 25900 PE | 10 | 70.20 | 11:36:53 | 60.40 | Time cap | -6,513 | -16,602 |
| 12:05:48 | 25900 CE | 10 | 56.81 | 12:17:15 | 134.97 | Time cap | +50,572 | +33,969 |

### S8 Adaptive Picker: 3 trade(s), 1 won, net +22,718

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 11:21:39 | 25900 PE | 5 | 67.08 | 11:31:49 | 65.17 | Time cap | -718 | -718 | Expiry momentum | EXPIRY |
| 11:43:28 | 25850 PE | 5 | 43.79 | 11:53:37 | 38.41 | Time cap | -1,826 | -2,545 | Expiry momentum | EXPIRY |
| 12:05:48 | 25900 CE | 5 | 56.81 | 12:17:15 | 134.97 | Time cap | +25,262 | +22,718 | Expiry momentum | EXPIRY |


## 2 Dec 2026 (recording starts 10:51)

### S1 Wall Fade v1 (frozen original): 8 trade(s), 5 won, net +991

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:57:28 | 25600 CE | 10 | 215.72 | 11:01:01 | 221.93 | Wall collapsed | +3,649 | +3,649 |
| 11:19:48 | 25600 CE | 10 | 231.05 | 11:25:53 | 233.13 | Wall collapsed | +946 | +4,595 |
| 11:41:09 | 25600 CE | 10 | 237.13 | 11:43:11 | 239.20 | Wall collapsed | +930 | +5,526 |
| 11:58:55 | 25550 CE | 10 | 239.16 | 12:00:56 | 232.48 | Wall collapsed | -4,749 | +776 |
| 12:30:23 | 25550 CE | 10 | 236.30 | 12:33:25 | 240.94 | Wall collapsed | +2,599 | +3,375 |
| 13:06:23 | 25600 CE | 10 | 240.09 | 13:11:27 | 246.41 | Wall collapsed | +3,683 | +7,058 |
| 13:26:41 | 25650 CE | 10 | 213.21 | 13:35:18 | 207.91 | Wall collapsed | -3,814 | +3,244 |
| 13:50:32 | 25600 CE | 10 | 231.55 | 13:51:33 | 228.70 | Wall collapsed | -2,253 | +991 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 5 trade(s), 4 won, net +18,970

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:57:28 | 25600 CE | 10 | 215.72 | 11:01:01 | 221.93 | Wall collapsed | +3,649 | +3,649 |
| 11:42:41 | 25600 PE | 10 | 181.08 | 11:50:48 | 199.50 | Wall collapsed | +11,624 | +15,273 |
| 12:30:23 | 25550 CE | 10 | 236.30 | 12:33:25 | 240.94 | Wall collapsed | +2,599 | +17,872 |
| 13:06:53 | 25650 PE | 10 | 196.63 | 13:09:25 | 191.44 | Wall collapsed | -3,717 | +14,154 |
| 13:24:39 | 25650 PE | 10 | 183.11 | 13:26:41 | 191.04 | Wall collapsed | +4,815 | +18,970 |

### V3 (V2 entries, new exits): 5 trade(s), 4 won, net +22,428

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:57:28 | 25600 CE | 10 | 215.72 | 11:04:04 | 223.68 | Higher limit not reached | +4,784 | +4,784 |
| 11:42:41 | 25600 PE | 10 | 181.08 | 11:53:50 | 204.32 | Higher limit not reached | +14,751 | +19,535 |
| 12:30:23 | 25550 CE | 10 | 236.30 | 12:36:28 | 249.41 | Sold higher (limit) | +8,094 | +27,629 |
| 13:06:53 | 25650 PE | 10 | 196.63 | 13:12:28 | 188.45 | No bounce: 3 min up | -5,657 | +21,972 |
| 13:24:39 | 25650 PE | 10 | 183.11 | 13:29:13 | 184.32 | Winner turned: stop | +456 | +22,428 |

### V4 (V2 + two entry rules): 2 trade(s), 1 won, net +247

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 11:49:17 | 25600 CE | 10 | 219.99 | 11:52:50 | 216.96 | Wall collapsed | -2,352 | -2,352 |
| 12:30:23 | 25550 CE | 10 | 236.30 | 12:33:25 | 240.94 | Wall collapsed | +2,599 | +247 |

### V5 (V2 + 4.9% limit target): 5 trade(s), 4 won, net +13,494

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:57:28 | 25600 CE | 10 | 215.72 | 11:01:01 | 221.93 | Wall collapsed | +3,649 | +3,649 |
| 11:42:41 | 25600 PE | 10 | 181.08 | 11:47:15 | 190.00 | +4.9% target (limit) | +5,461 | +9,110 |
| 12:30:23 | 25550 CE | 10 | 236.30 | 12:33:25 | 240.94 | Wall collapsed | +2,599 | +11,709 |
| 13:06:53 | 25650 PE | 10 | 196.63 | 13:09:25 | 191.44 | Wall collapsed | -3,717 | +7,991 |
| 13:24:39 | 25650 PE | 10 | 183.11 | 13:25:40 | 192.10 | +4.9% target (limit) | +5,503 | +13,494 |

### S6 Short Strangle / Iron Condor: 1 trade(s), 1 won, net +8,722

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:56:28 | sold 26100 CE + 25100 PE | 10 | credit 106.33 | 14:30:08 | bought back 92.52 | Time exit | +8,722 | +8,722 |

### S8 Adaptive Picker: 1 trade(s), 0 won, net -2,352

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 11:49:17 | 25600 CE | 10 | 219.99 | 11:52:50 | 216.96 | Wall collapsed | -2,352 | -2,352 | Quiet fade | RANGE |


## 3 Dec 2026

### S1 Wall Fade v1 (frozen original): 8 trade(s), 4 won, net +33,291

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:35:56 | 25600 CE | 10 | 211.20 | 10:41:31 | 196.91 | Wall collapsed | -9,643 | -9,643 |
| 10:58:46 | 25600 CE | 10 | 202.86 | 11:24:11 | 243.30 | Wall collapsed | +25,876 | +16,232 |
| 11:49:33 | 25550 CE | 10 | 219.19 | 11:51:04 | 209.25 | Wall collapsed | -6,834 | +9,399 |
| 12:31:10 | 25500 CE | 10 | 227.43 | 12:39:17 | 220.91 | Wall collapsed | -4,628 | +4,771 |
| 12:55:30 | 25500 CE | 10 | 214.06 | 12:57:32 | 217.08 | Wall collapsed | +1,582 | +6,353 |
| 13:13:17 | 25550 CE | 10 | 222.88 | 13:17:21 | 220.09 | Wall collapsed | -2,201 | +4,153 |
| 13:32:34 | 25600 CE | 10 | 204.82 | 13:35:38 | 224.10 | Wall collapsed | +12,145 | +16,298 |
| 13:58:29 | 25600 CE | 10 | 212.11 | 14:03:33 | 238.88 | Wall collapsed | +16,993 | +33,291 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 6 trade(s), 4 won, net +23,546

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:33 | 25550 CE | 10 | 217.88 | 10:49:38 | 219.80 | Wall collapsed | +863 | +863 |
| 11:06:22 | 25650 CE | 10 | 202.31 | 11:21:07 | 206.74 | Wall collapsed | +2,515 | +3,378 |
| 11:49:33 | 25550 CE | 10 | 219.19 | 11:51:04 | 209.25 | Wall collapsed | -6,834 | -3,456 |
| 13:07:42 | 25550 CE | 10 | 222.78 | 13:17:21 | 220.09 | Wall collapsed | -2,136 | -5,592 |
| 13:32:34 | 25600 CE | 10 | 204.82 | 13:35:38 | 224.10 | Wall collapsed | +12,145 | +6,553 |
| 13:58:29 | 25600 CE | 10 | 212.11 | 14:03:33 | 238.88 | Wall collapsed | +16,993 | +23,546 |

### V3 (V2 entries, new exits): 6 trade(s), 5 won, net +36,820

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:33 | 25550 CE | 10 | 217.88 | 10:52:11 | 227.58 | Sold higher (limit) | +5,910 | +5,910 |
| 11:06:22 | 25650 CE | 10 | 202.31 | 11:21:54 | 213.98 | Sold higher (limit) | +7,212 | +13,122 |
| 11:49:33 | 25550 CE | 10 | 219.19 | 11:51:04 | 209.25 | Wall collapsed | -6,834 | +6,288 |
| 13:07:42 | 25550 CE | 10 | 222.78 | 13:19:15 | 225.01 | Sold on the bounce (limit) | +1,056 | +7,344 |
| 13:32:34 | 25600 CE | 10 | 204.82 | 13:36:04 | 232.01 | Sold higher (limit) | +17,277 | +24,621 |
| 13:58:29 | 25600 CE | 10 | 212.11 | 14:04:26 | 231.49 | Winner turned: stop | +12,199 | +36,820 |

### V4 (V2 + two entry rules): 4 trade(s), 3 won, net +29,517

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 11:06:22 | 25650 CE | 10 | 202.31 | 11:21:07 | 206.74 | Wall collapsed | +2,515 | +2,515 |
| 13:07:42 | 25550 CE | 10 | 222.78 | 13:17:21 | 220.09 | Wall collapsed | -2,136 | +379 |
| 13:32:34 | 25600 CE | 10 | 204.82 | 13:35:38 | 224.10 | Wall collapsed | +12,145 | +12,524 |
| 13:58:29 | 25600 CE | 10 | 212.11 | 14:03:33 | 238.88 | Wall collapsed | +16,993 | +29,517 |

### V5 (V2 + 4.9% limit target): 6 trade(s), 4 won, net +6,458

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:43:33 | 25550 CE | 10 | 217.88 | 10:49:38 | 219.80 | Wall collapsed | +863 | +863 |
| 11:06:22 | 25650 CE | 10 | 202.31 | 11:21:07 | 206.74 | Wall collapsed | +2,515 | +3,378 |
| 11:49:33 | 25550 CE | 10 | 219.19 | 11:51:04 | 209.25 | Wall collapsed | -6,834 | -3,456 |
| 13:07:42 | 25550 CE | 10 | 222.78 | 13:10:54 | 233.70 | +4.9% target (limit) | +6,694 | +3,238 |
| 13:25:58 | 25550 CE | 10 | 234.84 | 13:26:29 | 230.57 | Wall collapsed | -3,179 | +59 |
| 13:58:29 | 25600 CE | 10 | 212.11 | 14:00:43 | 222.55 | +4.9% target (limit) | +6,399 | +6,458 |

### S6 Short Strangle / Iron Condor: 1 trade(s), 1 won, net +6,689

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:00:24 | sold 26100 CE + 25250 PE | 10 | credit 88.19 | 14:30:25 | bought back 77.55 | Time exit | +6,689 | +6,689 |

### S8 Adaptive Picker: 4 trade(s), 3 won, net +16,797

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 11:06:22 | 25650 CE | 10 | 202.31 | 11:21:07 | 206.74 | Wall collapsed | +2,515 | +2,515 | Normal fade | RANGE |
| 13:08:43 | 25550 CE | 10 | 226.05 | 13:17:21 | 220.09 | Wall collapsed | -4,262 | -1,747 | Normal fade | RANGE |
| 13:32:34 | 25600 CE | 10 | 204.82 | 13:35:38 | 224.10 | Wall collapsed | +12,145 | +10,398 | Normal fade | RANGE |
| 13:58:29 | 25600 CE | 10 | 212.11 | 14:00:43 | 222.55 | +4.9% target (limit) | +6,399 | +16,797 | Quiet fade | TREND_UP |


## 4 Dec 2026

### S1 Wall Fade v1 (frozen original): 1 trade(s), 0 won, net -11,118

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:09 | 25700 PE | 10 | 153.76 | 10:37:47 | 137.06 | Wall collapsed | -11,118 | -11,118 🛑 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 8 trade(s), 4 won, net +19,039

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:40 | 25650 CE | 10 | 193.49 | 10:35:45 | 217.71 | Wall collapsed | +15,367 | +15,367 |
| 10:50:58 | 25750 CE | 10 | 180.78 | 10:56:03 | 186.36 | Wall collapsed | +3,294 | +18,662 |
| 11:15:49 | 25800 CE | 10 | 163.76 | 11:30:02 | 158.48 | Wall collapsed | -3,725 | +14,937 |
| 11:45:15 | 25750 CE | 10 | 170.85 | 11:51:20 | 153.93 | Wall collapsed | -11,287 | +3,649 |
| 12:30:25 | 25700 CE | 10 | 173.87 | 12:36:30 | 182.43 | Wall collapsed | +5,238 | +8,887 |
| 12:51:44 | 25650 CE | 10 | 187.71 | 12:52:15 | 184.35 | Wall collapsed | -2,516 | +6,371 |
| 13:07:27 | 25700 CE | 10 | 162.94 | 13:11:30 | 183.00 | Wall collapsed | +12,716 | +19,087 |
| 13:33:19 | 25700 CE | 10 | 173.24 | 13:38:23 | 173.65 | Wall collapsed | -48 | +19,039 |

### V3 (V2 entries, new exits): 8 trade(s), 7 won, net +48,985

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:40 | 25650 CE | 10 | 193.49 | 10:35:59 | 225.36 | Sold higher (limit) | +20,330 | +20,330 |
| 10:50:58 | 25750 CE | 10 | 180.78 | 10:57:51 | 193.07 | Sold higher (limit) | +7,647 | +27,978 |
| 11:15:49 | 25800 CE | 10 | 163.76 | 11:30:32 | 165.40 | Sold on the bounce (limit) | +764 | +28,742 |
| 11:45:15 | 25750 CE | 10 | 170.85 | 11:51:20 | 153.93 | Wall collapsed | -11,287 | +17,455 |
| 12:30:25 | 25700 CE | 10 | 173.87 | 12:36:45 | 189.11 | Sold higher (limit) | +9,572 | +27,027 |
| 12:51:44 | 25650 CE | 10 | 187.71 | 12:52:55 | 189.59 | Sold on the bounce (limit) | +883 | +27,910 |
| 13:07:27 | 25700 CE | 10 | 162.94 | 13:12:49 | 189.67 | Sold higher (limit) | +17,043 | +44,953 |
| 13:33:19 | 25700 CE | 10 | 173.24 | 13:39:13 | 179.94 | Sold higher (limit) | +4,032 | +48,985 |

### V4 (V2 + two entry rules): 8 trade(s), 5 won, net +41,004

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:40 | 25650 CE | 10 | 193.49 | 10:35:45 | 217.71 | Wall collapsed | +15,367 | +15,367 |
| 10:50:58 | 25750 CE | 10 | 180.78 | 10:56:03 | 186.36 | Wall collapsed | +3,294 | +18,662 |
| 11:15:49 | 25800 CE | 10 | 163.76 | 11:30:02 | 158.48 | Wall collapsed | -3,725 | +14,937 |
| 11:46:16 | 25750 PE | 10 | 141.96 | 12:07:04 | 158.85 | Wall collapsed | +10,691 | +25,628 |
| 12:30:55 | 25700 CE | 10 | 172.81 | 12:36:30 | 182.43 | Wall collapsed | +5,927 | +31,556 |
| 12:51:44 | 25650 CE | 10 | 187.71 | 12:52:15 | 184.35 | Wall collapsed | -2,516 | +29,039 |
| 13:07:57 | 25700 CE | 10 | 164.02 | 13:11:30 | 183.00 | Wall collapsed | +12,013 | +41,053 |
| 13:33:19 | 25700 CE | 10 | 173.24 | 13:38:23 | 173.65 | Wall collapsed | -48 | +41,004 |

### V5 (V2 + 4.9% limit target): 9 trade(s), 6 won, net +14,702

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:40 | 25650 CE | 10 | 193.49 | 10:33:27 | 203.00 | +4.9% target (limit) | +5,824 | +5,824 |
| 10:50:28 | 25750 CE | 10 | 183.89 | 10:51:58 | 192.95 | +4.9% target (limit) | +5,547 | +11,371 |
| 11:07:12 | 25750 CE | 10 | 183.21 | 11:08:28 | 192.20 | +4.9% target (limit) | +5,503 | +16,874 |
| 11:25:28 | 25800 CE | 10 | 163.71 | 11:30:02 | 158.48 | Wall collapsed | -3,692 | +13,182 |
| 11:45:15 | 25750 CE | 10 | 170.85 | 11:51:20 | 153.93 | Wall collapsed | -11,287 | +1,894 |
| 12:30:25 | 25700 CE | 10 | 173.87 | 12:36:28 | 182.40 | +4.9% target (limit) | +5,219 | +7,113 |
| 12:51:44 | 25650 CE | 10 | 187.71 | 12:52:15 | 184.35 | Wall collapsed | -2,516 | +4,597 |
| 13:07:27 | 25700 CE | 10 | 162.94 | 13:09:28 | 170.95 | +4.9% target (limit) | +4,898 | +9,495 |
| 13:33:19 | 25700 CE | 10 | 173.24 | 13:37:30 | 181.75 | +4.9% target (limit) | +5,207 | +14,702 |

### S4 Buildup Scalp: 1 trade(s), 1 won, net +3,282

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:04:47 | 25450 PE | 10 | 132.77 | 10:06:23 | 116.48 | Premium stop (half sold at T1 first) | +3,282 | +3,282 |

### S6 Short Strangle / Iron Condor: 1 trade(s), 1 won, net +15,757

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:02:45 | sold 26050 CE + 25300 PE | 10 | credit 86.02 | 14:30:13 | bought back 61.44 | Time exit | +15,757 | +15,757 |

### S8 Adaptive Picker: 6 trade(s), 4 won, net +18,936

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 10:30:40 | 25650 CE | 10 | 193.49 | 10:35:45 | 217.71 | Wall collapsed | +15,367 | +15,367 | Normal fade | RANGE |
| 10:50:58 | 25750 CE | 10 | 180.78 | 10:56:03 | 186.36 | Wall collapsed | +3,294 | +18,662 | Normal fade | TREND_UP |
| 11:15:49 | 25800 CE | 10 | 163.76 | 11:30:02 | 158.48 | Wall collapsed | -3,725 | +14,937 | Quiet fade | TREND_UP |
| 11:52:52 | 25750 PE | 10 | 154.12 | 12:07:04 | 158.85 | Wall collapsed | +2,784 | +17,721 | Normal fade | RANGE |
| 13:11:30 | 25700 PE | 10 | 117.64 | 13:14:33 | 111.84 | Wall collapsed | -3,991 | +13,729 | Quiet fade | RANGE |
| 13:33:19 | 25700 CE | 10 | 173.24 | 13:37:30 | 181.75 | +4.9% target (limit) | +5,207 | +18,936 | Quiet fade | RANGE |


## 7 Dec 2026

### S1 Wall Fade v1 (frozen original): 10 trade(s), 5 won, net -1,668

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:26 | 25750 CE | 10 | 110.20 | 10:37:03 | 117.78 | Wall collapsed | +4,701 | +4,701 |
| 10:52:17 | 25750 PE | 10 | 99.34 | 10:54:50 | 100.62 | Wall collapsed | +630 | +5,331 |
| 11:10:03 | 25800 PE | 10 | 98.77 | 11:11:04 | 98.36 | Wall collapsed | -465 | +4,865 |
| 11:26:18 | 25750 CE | 10 | 125.25 | 11:33:54 | 113.75 | Wall collapsed | -7,701 | -2,836 |
| 11:49:07 | 25750 PE | 10 | 82.36 | 12:03:19 | 90.20 | Wall collapsed | +4,912 | +2,076 |
| 12:30:11 | 25750 PE | 10 | 101.25 | 12:30:42 | 105.77 | Wall collapsed | +2,729 | +4,806 |
| 12:45:55 | 25750 PE | 10 | 82.36 | 12:48:26 | 81.34 | Wall collapsed | -836 | +3,970 |
| 13:03:40 | 25750 CE | 10 | 109.14 | 13:16:52 | 98.33 | Wall collapsed | -7,228 | -3,259 |
| 13:32:06 | 25750 CE | 10 | 104.12 | 13:35:39 | 107.51 | Wall collapsed | +1,992 | -1,267 |
| 13:50:51 | 25750 PE | 10 | 82.21 | 13:55:55 | 81.86 | Wall collapsed | -401 | -1,668 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 9 trade(s), 6 won, net +12,320

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:26 | 25750 CE | 10 | 110.20 | 10:37:03 | 117.78 | Wall collapsed | +4,701 | +4,701 |
| 10:52:17 | 25750 PE | 10 | 99.34 | 10:54:50 | 100.62 | Wall collapsed | +630 | +5,331 |
| 11:10:03 | 25800 CE | 10 | 101.88 | 11:18:10 | 107.26 | Wall collapsed | +3,286 | +8,617 |
| 11:33:24 | 25750 PE | 10 | 78.46 | 12:03:19 | 90.20 | Wall collapsed | +7,448 | +16,065 |
| 12:30:11 | 25750 PE | 10 | 101.25 | 12:30:42 | 105.77 | Wall collapsed | +2,729 | +18,794 |
| 12:45:55 | 25750 PE | 10 | 82.36 | 12:48:26 | 81.34 | Wall collapsed | -836 | +17,958 |
| 13:03:40 | 25750 CE | 10 | 109.14 | 13:16:52 | 98.33 | Wall collapsed | -7,228 | +10,730 |
| 13:32:06 | 25750 CE | 10 | 104.12 | 13:35:39 | 107.51 | Wall collapsed | +1,992 | +12,721 |
| 13:50:51 | 25750 PE | 10 | 82.21 | 13:55:55 | 81.86 | Wall collapsed | -401 | +12,320 |

### V3 (V2 entries, new exits): 9 trade(s), 6 won, net +7,980

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:26 | 25750 CE | 10 | 110.20 | 10:37:36 | 113.38 | Winner turned: stop | +1,846 | +1,846 |
| 10:52:17 | 25750 PE | 10 | 99.34 | 10:57:50 | 104.29 | Sold higher (limit) | +3,011 | +4,857 |
| 11:10:03 | 25800 CE | 10 | 101.88 | 11:20:31 | 103.43 | Winner turned: stop | +801 | +5,658 |
| 11:33:24 | 25750 PE | 10 | 78.46 | 12:05:22 | 93.37 | Sold higher (limit) | +9,505 | +15,163 |
| 12:30:11 | 25750 PE | 10 | 101.25 | 12:30:56 | 100.54 | Winner turned: stop | -664 | +14,499 |
| 12:45:55 | 25750 PE | 10 | 82.36 | 12:48:54 | 83.18 | Sold on the bounce (limit) | +358 | +14,857 |
| 13:03:40 | 25750 CE | 10 | 109.14 | 13:16:52 | 98.33 | Wall collapsed | -7,228 | +7,629 |
| 13:32:06 | 25750 CE | 10 | 104.12 | 13:36:06 | 104.43 | Winner turned: stop | -7 | +7,622 |
| 13:50:51 | 25750 PE | 10 | 82.21 | 13:56:32 | 83.03 | Sold on the bounce (limit) | +358 | +7,980 |

### V4 (V2 + two entry rules): 5 trade(s), 4 won, net +18,064

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:26 | 25750 CE | 10 | 110.20 | 10:37:03 | 117.78 | Wall collapsed | +4,701 | +4,701 |
| 11:04:59 | 25750 CE | 10 | 129.65 | 11:18:10 | 136.12 | Wall collapsed | +3,950 | +8,651 |
| 11:33:24 | 25750 PE | 10 | 78.46 | 12:03:19 | 90.20 | Wall collapsed | +7,448 | +16,099 |
| 12:30:11 | 25750 PE | 10 | 101.25 | 12:30:42 | 105.77 | Wall collapsed | +2,729 | +18,828 |
| 12:47:26 | 25750 CE | 10 | 111.38 | 12:55:34 | 110.54 | Wall collapsed | -764 | +18,064 |

### V5 (V2 + 4.9% limit target): 10 trade(s), 7 won, net +4,668

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:26 | 25750 CE | 10 | 110.20 | 10:35:36 | 115.60 | +4.9% target (limit) | +3,286 | +3,286 |
| 10:50:46 | 25750 PE | 10 | 97.38 | 10:52:41 | 102.20 | +4.9% target (limit) | +2,930 | +6,216 |
| 11:08:01 | 25800 CE | 10 | 97.28 | 11:09:34 | 102.05 | +4.9% target (limit) | +2,897 | +9,113 |
| 11:24:47 | 25750 CE | 10 | 125.25 | 11:33:54 | 113.75 | Wall collapsed | -7,701 | +1,413 |
| 11:49:07 | 25750 PE | 10 | 82.36 | 11:50:48 | 86.40 | +4.9% target (limit) | +2,447 | +3,859 |
| 12:30:11 | 25750 PE | 10 | 101.25 | 12:30:28 | 106.25 | +4.9% target (limit) | +3,041 | +6,900 |
| 12:45:55 | 25750 PE | 10 | 82.36 | 12:48:26 | 81.34 | Wall collapsed | -836 | +6,064 |
| 13:03:40 | 25750 CE | 10 | 109.14 | 13:16:52 | 98.33 | Wall collapsed | -7,228 | -1,164 |
| 13:32:06 | 25750 CE | 10 | 104.12 | 13:34:39 | 109.25 | +4.9% target (limit) | +3,120 | +1,956 |
| 13:49:51 | 25750 CE | 10 | 91.18 | 13:51:41 | 95.65 | +4.9% target (limit) | +2,712 | +4,668 |

### S8 Adaptive Picker: 5 trade(s), 3 won, net +8,459

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 10:30:26 | 25750 CE | 10 | 110.20 | 10:35:36 | 115.60 | +4.9% target (limit) | +3,286 | +3,286 | Quiet fade | RANGE |
| 11:04:59 | 25750 CE | 10 | 129.65 | 11:16:45 | 136.05 | +4.9% target (limit) | +3,905 | +7,191 | Quiet fade | RANGE |
| 11:42:01 | 25750 CE | 10 | 114.64 | 11:45:04 | 113.43 | Wall collapsed | -1,009 | +6,182 | Quiet fade | RANGE |
| 12:30:11 | 25750 PE | 10 | 101.25 | 12:30:28 | 106.25 | +4.9% target (limit) | +3,041 | +9,223 | Quiet fade | RANGE |
| 12:47:26 | 25750 CE | 10 | 111.38 | 12:55:34 | 110.54 | Wall collapsed | -764 | +8,459 | Normal fade | RANGE |


## 8 Dec 2026 (expiry day)

### S1 Wall Fade v1 (frozen original): 5 trade(s), 1 won, net -11,834

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:20 | 26100 PE | 10 | 53.21 | 10:39:58 | 58.56 | Wall collapsed | +3,342 | +3,342 |
| 11:01:15 | 26100 PE | 10 | 49.65 | 11:07:20 | 43.36 | Wall collapsed | -4,204 | -863 |
| 11:22:35 | 26100 CE | 10 | 72.01 | 11:39:27 | 63.33 | Wall collapsed | -5,789 | -6,652 |
| 11:54:40 | 26100 CE | 10 | 46.63 | 11:56:11 | 41.86 | Wall collapsed | -3,214 | -9,866 |
| 12:30:08 | 26050 CE | 10 | 50.80 | 12:37:24 | 47.96 | Wall collapsed | -1,968 | -11,834 🛑 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 6 trade(s), 2 won, net -2,050

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:20 | 26100 PE | 10 | 53.21 | 10:39:58 | 58.56 | Wall collapsed | +3,342 | +3,342 |
| 11:01:15 | 26100 PE | 10 | 49.65 | 11:22:04 | 39.45 | Wall collapsed | -6,741 | -3,399 |
| 11:37:25 | 26100 CE | 10 | 71.15 | 11:44:31 | 68.11 | Wall collapsed | -2,129 | -5,528 |
| 11:59:44 | 26050 PE | 10 | 36.00 | 12:08:58 | 64.80 | T2 target (half sold at T1 first) | +13,887 | +8,358 |
| 12:30:08 | 26050 CE | 10 | 50.80 | 12:37:24 | 47.96 | Wall collapsed | -1,968 | +6,390 |
| 12:52:38 | 26050 CE | 10 | 41.20 | 12:59:00 | 28.36 | Premium stop | -8,441 | -2,050 |

### V3 (V2 entries, new exits): 6 trade(s), 2 won, net -714

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:20 | 26100 PE | 10 | 53.21 | 10:40:03 | 60.62 | Sold higher (limit) | +4,678 | +4,678 |
| 11:01:15 | 26100 PE | 10 | 49.65 | 11:22:04 | 39.45 | Wall collapsed | -6,741 | -2,063 |
| 11:37:25 | 26100 CE | 10 | 71.15 | 11:44:31 | 68.11 | Wall collapsed | -2,129 | -4,192 |
| 11:59:44 | 26050 PE | 10 | 36.00 | 12:08:58 | 64.80 | T2 target (half sold at T1 first) | +13,887 | +9,695 |
| 12:30:08 | 26050 CE | 10 | 50.80 | 12:37:24 | 47.96 | Wall collapsed | -1,968 | +7,727 |
| 12:52:38 | 26050 CE | 10 | 41.20 | 12:59:00 | 28.36 | Premium stop | -8,441 | -714 |

### V4 (V2 + two entry rules): 2 trade(s), 0 won, net -13,820

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:38:57 | 26100 CE | 10 | 54.37 | 10:41:59 | 43.66 | Wall collapsed | -7,079 | -7,079 |
| 11:01:15 | 26100 PE | 10 | 49.65 | 11:22:04 | 39.45 | Wall collapsed | -6,741 | -13,820 🛑 |

### V5 (V2 + 4.9% limit target): 8 trade(s), 6 won, net +1,778

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:20 | 26100 PE | 10 | 53.21 | 10:33:31 | 55.85 | +4.9% target (limit) | +1,584 | +1,584 |
| 10:48:34 | 26050 CE | 10 | 75.07 | 10:48:56 | 78.75 | +4.9% target (limit) | +2,225 | +3,808 |
| 11:05:19 | 26100 PE | 10 | 46.73 | 11:05:26 | 49.05 | +4.9% target (limit) | +1,386 | +5,194 |
| 11:23:05 | 26100 PE | 10 | 38.84 | 11:23:45 | 40.75 | +4.9% target (limit) | +1,132 | +6,326 |
| 11:38:56 | 26100 CE | 10 | 62.46 | 11:39:33 | 65.55 | +4.9% target (limit) | +1,861 | +8,187 |
| 11:54:40 | 26100 CE | 10 | 46.63 | 11:56:11 | 41.86 | Wall collapsed | -3,214 | +4,974 |
| 12:30:08 | 26050 CE | 10 | 50.80 | 12:30:33 | 53.30 | +4.9% target (limit) | +1,496 | +6,470 |
| 12:46:02 | 26050 PE | 10 | 50.25 | 12:50:36 | 43.21 | Wall collapsed | -4,692 | +1,778 |

### S3 PCR Scalp: 2 trade(s), 0 won, net -5,034

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 11:28:14 | 26100 CE | 10 | 79.17 | 11:35:23 | 76.54 | PCR reversal | -1,875 | -1,875 |
| 11:51:37 | 26100 CE | 10 | 61.16 | 11:52:38 | 56.51 | PCR reversal | -3,158 | -5,034 |

### S7 Expiry Scalp: 4 trade(s), 3 won, net +52,482

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 09:46:12 | 25950 CE | 10 | 70.98 | 09:56:21 | 70.42 | Time cap | -520 | -520 |
| 10:09:01 | 26000 CE | 10 | 50.05 | 10:19:10 | 97.76 | Time cap | +30,828 | +30,308 |
| 11:20:01 | 26100 CE | 10 | 67.18 | 11:30:17 | 77.11 | Time cap | +6,291 | +36,599 |
| 11:51:07 | 26100 PE | 10 | 44.42 | 12:01:16 | 69.08 | Time cap | +15,883 | +52,482 |

### S8 Adaptive Picker: 4 trade(s), 3 won, net +26,146

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 09:46:12 | 25950 CE | 5 | 70.98 | 09:56:21 | 70.42 | Time cap | -284 | -284 | Expiry momentum | EXPIRY |
| 10:09:01 | 26000 CE | 5 | 50.05 | 10:19:10 | 97.76 | Time cap | +15,390 | +15,107 | Expiry momentum | EXPIRY |
| 11:20:01 | 26100 CE | 5 | 67.18 | 11:30:17 | 77.11 | Time cap | +3,122 | +18,229 | Expiry momentum | EXPIRY |
| 11:51:07 | 26100 PE | 5 | 44.42 | 12:01:16 | 69.08 | Time cap | +7,918 | +26,146 | Expiry momentum | EXPIRY |


## 9 Dec 2026

### S1 Wall Fade v1 (frozen original): 8 trade(s), 5 won, net -7,912

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:24 | 25950 PE | 10 | 175.90 | 10:44:36 | 185.99 | Wall collapsed | +6,228 | +6,228 |
| 11:03:54 | 25900 CE | 10 | 225.87 | 11:17:40 | 235.96 | Wall collapsed | +6,151 | +12,378 |
| 11:33:04 | 25950 PE | 10 | 173.01 | 11:38:09 | 159.60 | Wall collapsed | -9,014 | +3,365 |
| 11:53:23 | 25950 PE | 10 | 155.15 | 12:03:05 | 160.49 | Wall collapsed | +3,178 | +6,543 |
| 12:30:02 | 25950 CE | 10 | 206.28 | 12:32:05 | 211.19 | Wall collapsed | +2,820 | +9,363 |
| 12:47:18 | 25950 CE | 10 | 212.81 | 13:14:21 | 193.13 | Wall collapsed | -13,143 | -3,780 |
| 13:29:37 | 25900 CE | 10 | 206.25 | 13:31:38 | 207.08 | Wall collapsed | +173 | -3,606 |
| 13:52:26 | 25850 CE | 10 | 229.32 | 14:00:36 | 223.30 | Wall collapsed | -4,306 | -7,912 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 6 trade(s), 2 won, net -10,591

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:24 | 25950 PE | 10 | 175.90 | 10:44:36 | 185.99 | Wall collapsed | +6,228 | +6,228 |
| 11:17:10 | 25900 PE | 10 | 152.94 | 11:19:43 | 148.93 | Wall collapsed | -2,884 | +3,343 |
| 11:35:06 | 25950 PE | 10 | 164.27 | 11:38:09 | 159.60 | Wall collapsed | -3,330 | +13 |
| 11:53:23 | 25950 PE | 10 | 155.15 | 12:03:05 | 160.49 | Wall collapsed | +3,178 | +3,191 |
| 12:30:34 | 25950 CE | 10 | 211.60 | 12:32:05 | 211.19 | Wall collapsed | -639 | +2,552 |
| 12:47:18 | 25950 CE | 10 | 212.81 | 13:14:21 | 193.13 | Wall collapsed | -13,143 | -10,591 🛑 |

### V3 (V2 entries, new exits): 8 trade(s), 5 won, net -2,961

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:24 | 25950 PE | 10 | 175.90 | 10:46:19 | 192.71 | Sold higher (limit) | +10,587 | +10,587 |
| 11:17:10 | 25900 PE | 10 | 152.94 | 11:20:28 | 154.47 | Sold on the bounce (limit) | +710 | +11,297 |
| 11:35:06 | 25950 PE | 10 | 164.27 | 11:41:09 | 155.17 | No bounce: 3 min up | -6,204 | +5,093 |
| 11:53:23 | 25950 PE | 10 | 155.15 | 12:04:28 | 166.14 | Sold higher (limit) | +6,843 | +11,936 |
| 12:30:34 | 25950 CE | 10 | 211.60 | 12:32:06 | 213.72 | Sold on the bounce (limit) | +1,002 | +12,938 |
| 12:47:18 | 25950 CE | 10 | 212.81 | 13:14:21 | 193.13 | Wall collapsed | -13,143 | -204 |
| 13:29:37 | 25900 CE | 10 | 206.25 | 13:33:09 | 200.89 | Winner turned: stop | -3,842 | -4,046 |
| 13:52:26 | 25850 CE | 10 | 229.32 | 14:02:03 | 231.61 | Sold on the bounce (limit) | +1,085 | -2,961 |

### V4 (V2 + two entry rules): 4 trade(s), 2 won, net -1,580

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:24 | 25950 PE | 10 | 175.90 | 10:44:36 | 185.99 | Wall collapsed | +6,228 | +6,228 |
| 11:24:53 | 25950 CE | 10 | 214.82 | 11:34:05 | 216.26 | Wall collapsed | +556 | +6,784 |
| 11:49:20 | 25950 PE | 10 | 163.36 | 12:03:05 | 160.49 | Wall collapsed | -2,161 | +4,623 |
| 12:40:12 | 25950 CE | 10 | 230.65 | 12:41:13 | 221.71 | Wall collapsed | -6,202 | -1,580 |

### V5 (V2 + 4.9% limit target): 6 trade(s), 2 won, net -10,026

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:30:24 | 25950 PE | 10 | 175.90 | 10:32:56 | 184.55 | +4.9% target (limit) | +5,293 | +5,293 |
| 11:17:10 | 25900 PE | 10 | 152.94 | 11:19:43 | 148.93 | Wall collapsed | -2,884 | +2,409 |
| 11:35:06 | 25950 PE | 10 | 164.27 | 11:38:09 | 159.60 | Wall collapsed | -3,330 | -921 |
| 11:53:23 | 25950 PE | 10 | 155.15 | 11:58:22 | 162.80 | +4.9% target (limit) | +4,677 | +3,756 |
| 12:30:34 | 25950 CE | 10 | 211.60 | 12:32:05 | 211.19 | Wall collapsed | -639 | +3,116 |
| 12:47:18 | 25950 CE | 10 | 212.81 | 13:14:21 | 193.13 | Wall collapsed | -13,143 | -10,026 🛑 |

### S6 Short Strangle / Iron Condor: 1 trade(s), 1 won, net +9,070

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:00:28 | sold 26450 CE + 25550 PE | 10 | credit 95.62 | 14:30:17 | bought back 81.30 | Time exit | +9,070 | +9,070 |

### S8 Adaptive Picker: 4 trade(s), 2 won, net -1,580

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 10:30:24 | 25950 PE | 10 | 175.90 | 10:44:36 | 185.99 | Wall collapsed | +6,228 | +6,228 | Normal fade | RANGE |
| 11:24:53 | 25950 CE | 10 | 214.82 | 11:34:05 | 216.26 | Wall collapsed | +556 | +6,784 | Quiet fade | RANGE |
| 11:49:20 | 25950 PE | 10 | 163.36 | 12:03:05 | 160.49 | Wall collapsed | -2,161 | +4,623 | Quiet fade | RANGE |
| 12:40:12 | 25950 CE | 10 | 230.65 | 12:41:13 | 221.71 | Wall collapsed | -6,202 | -1,580 | Quiet fade | RANGE |


## 10 Dec 2026

### S1 Wall Fade v1 (frozen original): 6 trade(s), 1 won, net -10,025

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:34:32 | 25850 CE | 10 | 189.04 | 10:43:40 | 181.74 | Wall collapsed | -5,074 | -5,074 |
| 10:58:55 | 25900 PE | 10 | 162.26 | 11:02:59 | 162.41 | Wall collapsed | -200 | -5,274 |
| 11:18:14 | 25850 CE | 10 | 188.21 | 11:50:19 | 191.16 | Wall collapsed | +1,577 | -3,698 |
| 12:30:28 | 25850 PE | 10 | 137.79 | 12:37:14 | 138.01 | Wall collapsed | -117 | -3,815 |
| 12:52:40 | 25850 PE | 10 | 139.39 | 12:55:12 | 136.49 | Wall collapsed | -2,143 | -5,958 |
| 13:10:25 | 25800 PE | 10 | 128.82 | 13:24:41 | 122.93 | Wall collapsed | -4,067 | -10,025 🛑 |

### V2 Wall Fade (the LIVE strategy; this is its paper copy): 2 trade(s), 0 won, net -15,224

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:34:32 | 25850 CE | 10 | 189.04 | 10:43:40 | 181.74 | Wall collapsed | -5,074 | -5,074 |
| 10:59:57 | 25900 CE | 10 | 169.17 | 11:12:09 | 154.00 | Wall collapsed | -10,149 | -15,224 🛑 |

### V3 (V2 entries, new exits): 2 trade(s), 0 won, net -15,224

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:34:32 | 25850 CE | 10 | 189.04 | 10:43:40 | 181.74 | Wall collapsed | -5,074 | -5,074 |
| 10:59:57 | 25900 CE | 10 | 169.17 | 11:12:09 | 154.00 | Wall collapsed | -10,149 | -15,224 🛑 |

### V4 (V2 + two entry rules): 2 trade(s), 0 won, net -5,829

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 12:31:29 | 25850 PE | 10 | 140.32 | 12:37:14 | 138.01 | Wall collapsed | -1,762 | -1,762 |
| 13:10:25 | 25800 PE | 10 | 128.82 | 13:24:41 | 122.93 | Wall collapsed | -4,067 | -5,829 |

### V5 (V2 + 4.9% limit target): 3 trade(s), 1 won, net -13,662

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:34:32 | 25850 CE | 10 | 189.04 | 10:38:31 | 198.35 | +4.9% target (limit) | +5,701 | +5,701 |
| 10:59:57 | 25900 CE | 10 | 169.17 | 11:12:09 | 154.00 | Wall collapsed | -10,149 | -4,448 |
| 11:27:23 | 25850 PE | 10 | 143.06 | 11:33:00 | 129.27 | Wall collapsed | -9,214 | -13,662 🛑 |

### S6 Short Strangle / Iron Condor: 1 trade(s), 0 won, net -3,601

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |
|---|---|---|---|---|---|---|---|---|
| 10:04:34 | sold 26300 CE + 25550 PE | 10 | credit 85.20 | 14:30:21 | bought back 90.39 | Time exit | -3,601 | -3,601 |

### S8 Adaptive Picker: 2 trade(s), 1 won, net +2,554

| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far | Playbook | Market at entry |
|---|---|---|---|---|---|---|---|---|---|---|
| 12:33:04 | 25850 PE | 10 | 139.62 | 12:37:14 | 138.01 | Wall collapsed | -1,307 | -1,307 | Quiet fade | RANGE |
| 13:10:25 | 25800 PE | 10 | 128.82 | 13:16:23 | 135.15 | +4.9% target (limit) | +3,861 | +2,554 | Quiet fade | TREND_DOWN |

