# 15 Dec 2026 (expiry): first live expiry morning of S8, and the momentum study

Live S8 (5 lots): net −6,728 (gross −6,581). Paper S8: +13,137 on the same 5 signals. The gap:
- 09:46 25900 PE (paper +13,016) and 11:26 25900 CE (+1,374): the 1% buy limit did not fill, the price jumped.
- 10:48 25900 CE: filled, −2,129 gross (paper −1,970 net).
- 11:58 25850 PE: bought 35.05. A sell order not placed by the algo (325 @ 36.00) was waiting, so at the stop (12:01:32, bid 26.00) the broker went to MANUAL and did not sell. Sold outside at 21.35 (12:16:49): −4,452 gross; at the stop about −2,940.
- 12:16 25900 CE (paper +3,931): skipped 2 seconds before that sale, because the position was still open.

Other paper: S7 +26.5k, S15 = S16 = S8 +13.1k, S17 +3.1k against V3 −15.5k (first live-data day of the 10-minute rule), V2 −12.8k, V5 −12.5k, V4 −3.5k, S1 +2.1k. The new entries all lost: S9 −10.8k, S10 −3.1k, S11 −11.0k, S13 −10.1k, S14 −11.1k; S12 no trade.

Study (research/expiry_momentum_2026-12-15; 3 expiry days, 12 trades, 5 lots; 1 Dec has no ticks):
- As built +62.0k. Direction filter (CE only above the day's average, PE only below) +53.0k: no help. Break of 5+ points +74.5k, 10+ points +13.1k: no stable gain.
- Live prices (8 and 15 Dec, own simulation): 30s/30s +40.0k; live entry +26.1k; live exit +34.8k; both +4.9k. Faster was worse (false breaks, earlier trailing stops).
- Buy limit: at 3% or 5% all 9 entries fill, at 1% 8 of 9 in the model. The model is optimistic: it fills 11:26 at 1%, which really missed. 09:46 needs about 2.6% (67.95 on an ask of 66.25), so 3% is marginal and 5% is not. Extra cost is small because the order fills at the market price.
Proposed, undecided: a separate 5% limit for expiry-morning trades only (normal trades all filled at 1%), before the next expiry.
The scheduled 15:43 run never fired (session not active); run 16 Dec 00:0x.
