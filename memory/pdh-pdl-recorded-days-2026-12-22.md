# Previous day high / low (PDH / PDL) on our recorded December days (22 Dec 2026)

The user's idea (22 Dec, from the Replay chart's "Prev day H/L/C" lines): trade when NIFTY reaches yesterday's high or low. Tested on our own ticks, 3-21 Dec 2026 (13 days; 1-2 Dec have no ticks). `research/pdh_pdl_2026-12-22/` (`run.py`, `summary.py`, `results.json`).

Method: first touch of PDH and of PDL each day, 09:16-15:00, by tick. ATM option of the recorded chain's expiry, prices from the option ticks (all 294 fills), +0.5% buy / −0.5% sell like paper, Dhan charges, 5 lots of 65. Bounce = the level holds (from below at PDH → PE, from above at PDL → CE; gap days the other way); break = the opposite option. Entry at the touch, or after a 1-minute close confirming bounce/break (within 15 min). Exits: 15/30/60 min, 15:15, NIFTY points stop/target 15/30 and 20/40.

**13 touches on 13 days** (8 PDL, 5 PDH). After the touch NIFTY went through the level in 9 of 13 at 15 min, 8 at 30 min, 7 at 60 min: a coin flip. Average 30-min move −0.2 points.

| Version (5 lots, after charges) | Trades | Won | Net |
|---|---|---|---|
| Bounce, at the touch, sell after 60 min | 13 | 5 | +33,439 |
| Bounce, confirmed, sell after 60 min | 11 | 5 | +39,580 |
| Bounce, at the touch, sell after 15 min | 13 | 3 | +21,965 |
| Bounce, at the touch, hold to 15:15 | 13 | 5 | −40,698 |
| Break, at the touch, hold to 15:15 | 13 | 7 | +11,993 |
| Break, confirmed, sell after 60 min | 12 | 5 | −39,600 |
| NIFTY-points stops/targets (any) | 11-13 | 2-6 | −27,000 to +5,900 |

- **Every positive version is two trades:** the bounce results come from 4 Dec PDL (+48k / +53k, NIFTY bounced 250 pts) and 15 Dec PDH (+26k / +46k, 15 Dec expiry). Without its best two trades every version loses (bounce 60 min −66k, bounce 15 min −52k, break 15:15 −44k).
- 24 versions tried on 13 events: the best of them is what chance alone would give. No edge shown; not built as a strategy.
- If revisited: needs the two-year 1-minute data (on the user's request only, see the five-year rule), and something extra at the touch (OI wall at the level, time of day, gap or not).
