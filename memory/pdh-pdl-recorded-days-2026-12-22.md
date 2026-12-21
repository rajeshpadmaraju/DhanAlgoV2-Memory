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

## OI wall at the touch (22 Dec, the user's follow-up) — `wall.py`, `wall_reverse.py`

Wall as the engine's `_identify_walls`: touch from below → call OI on strikes above spot, from above → put OI below spot, at the last 30 s snapshot before the touch. "Wall at the level" = one of that side's top-3 OI strikes is within 50 points of the level (also tried: the biggest only, growing or falling over 10 minutes).

- **The usual reading fails:** bounce when there is a wall loses in every version (top-3 wall: 7 touches, −6k to −71k; biggest wall: 2 touches). Break when there is no wall loses in every version too (6 touches, −16k to −86k).
- **The data says the reverse:** with a top-3 wall at the level NIFTY went through it 6 of 7 at 15 and 60 min (+45 pts on average after 60 min); without one it came back 5 of 6 at 60 min (−80 pts).
- **Reverse rule** (wall → break, no wall → bounce), at the touch, sell after 60 min: 13 trades, 11 won, +142,866; without the best one +89,498, without the best two +43,468. Every timed exit positive (15 min +96k, 30 min +117k); points stop/targets about zero; confirmed entries a bit weaker.
- **Not proven:** the rule was read off these same 13 touches after trying several wall versions both ways. 4 Dec and 15 Dec (both "no wall → bounce") are again the two biggest trades. Needs a test on data it was not chosen on: the 1-minute option history has OI for ATM ±10 strikes (2022-2026), so it can be checked there, on the user's request (five-year rule).
