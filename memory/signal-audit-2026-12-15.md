# Why S8's two losers on 14 Dec were taken: signal audit (15 Dec 2026)

User: "why did S8 take two trades which went opposite; is there a mistake or a wrong signal; how can we find it?" Scripts: research/signal_audit_2026-12-15 (audit.py, gate.py, results*.txt).

No bug: entries follow the rules and the replay reproduces them. But two of the three required checks passed on almost nothing:
- "Wall is holding" passes on a tie (1 update up, 1 down). 10:37: floor −5,095 in 2 min, −3.2% in 10 min. 11:54: −249, −1.9%. The 11:37 winner: 2 up, +4,613.
- "PCR moving our way" passes on any rise: +0.004, +0.001, +0.001 on the three trades. The ordinary one-minute change of PCR is 0.0034 (median), so this check was noise.
- Not looked at by the fade: writers' 15-min flow was against all three (−1.3% to −1.5%); NIFTY was 99-153 below the open; trade 3's floor was 79 points away (limit 80).

Design flaw found: PCR = all put OI / all call OI over the snapshot's strike window, and the window moves with NIFTY (51 times on 14 Dec, PCR jumping 0.07-0.10 each time). The PCR check can pass or fail because the window moved. Not the cause on 14 Dec (window unchanged at the three entries); 3 of S8's 34 and 7 of V2's 68 entries had a moved window.

All fades, 10 days, day stop off: wall score 0 vs +1 or more: V2 −10.7k (34 trades) vs +62.0k (34); S8 −3.2k (19) vs +47.1k (15). PCR step under 0.005 vs more: V2 −14.1k vs +34.6k. Five warnings (tie, wall fell in 2 min, other side +5% in 10 min, flow against, 40+ below/above the open): S8 with 0-2 warnings 26 trades +80.0k, with 3-4 warnings 8 trades −36.1k (1 won); both 14 Dec losers had 4, the winner 2.

But replayed as rules (a skipped trade frees the slot for the next one), skipping on warnings did not help: S8 +111.8k → +107.3k (3+) / +110.3k (4+); S15 +134.9k → +128.3k / +138.4k; V2 and V3 worse. Only "wall must be growing, a tie is not enough" helped most versions: V2 +38.4k → +94.7k, V3 +94.3k → +107.3k, S15 +134.9k → +140.2k, S8 +111.8k → +109.1k. So the warnings are a way to SEE weak signals, not yet a proven filter.

Proposed, undecided: show the audit (each check's margin + warnings) on every trade and in the day report; compute PCR on a fixed strike set in the paper strategies.

## Built 15 Dec 2026 (user: "yes add the signal audit")

- Backend: `app/modules/strategies/signal_audit.py` (`is_fade`, `measure`, `warnings`, `describe`, `attach`); called at the end of `engine._enter_trade`, after the live order is submitted, inside a catch-all so it can never block an entry. Every wall fade of every strategy (S1 and its versions, S8's fades, S15's fades) gets `PaperTrade.signal_audit` = {count, of, warnings, checks} and a "Signal audit: ..." line in its notes. Settings `SIGNAL_AUDIT_ENABLED`, `AUDIT_*` in config.py. Day report and replay report: new "## Signal audit" section (`report.audit_lines`): one row per fade (strategies that bought the same option in the same minute share it), then fades with 0-2 against 3+ warnings.
- Frontend: badge "n/5 warnings" next to the signal name on closed trades and open positions of the strategy page (hover = the full line).
- Checks: built audit on the replay gives the research split for S8 exactly (26 trades +80,003 / 8 trades −36,059; 14 Dec losers 4 warnings each). All 496 trades of the 18 strategies on the 10 days are identical with and without the audit. 565 tests pass (14 new; 10 deliberate breaks all caught).
- Seen on the first full table (14 Dec, all strategies): the warnings pointed the WRONG way that day outside S8: fades with 3+ warnings 13 trades, 9 won, +9.8k; with 0-2 warnings 23 trades, 10 won, −9.9k. Keep it as observation.
- Not done: the PCR strike-window fix (suggested, the user has not asked for it).

## "The wall must be growing" day by day (growing.py, results_growing.txt)

Rule = OIM build threshold 1 instead of 0 (`S1V2_/S1V3_/S15_/S8_OIM_BUILD_THRESHOLD`). 10 days, 10 lots, day stop on.
- V2 +38.4k → +94.7k (+40.2k of the +56.3k gain is 11 Dec alone, where it avoids the early day stop); V3 +94.3k → +107.3k (better on 5 days, worse on 5); S15 +134.9k → +140.2k (better 2 days, worse 4); S8 +111.8k → +109.1k (better 2, worse 4).
- It mostly DELAYS entries by a minute or two rather than removing them (4 Dec 10:30 → 10:31, 11 Dec 12:33 → 12:46), and later entries shift. Worst trade grows for S8/S15: −20.5k (9 Dec 12:45) against −10.1k.
- 14 Dec: S8 skips the 10:37 loser but still takes 11:55 (−10.4k), ends +0.1k; S15 ends +13.3k.
- Verdict given to the user: not a reliable improvement; rests on one or two days per strategy.

## Levels of the five checks against profit, reverse-engineered (levels.py, levels_replay.py, s8_trades_checks.md)

S8's 34 fades (day stop off), V2's 68 as a cross-check. In the LIST of trades taken:
- Support's OI over 2 min: rose 1%+ → S8 13 trades, 10 won, +51.7k; V2 24, 17 won, +81.6k. Rose under 1% → S8 12, 3 won, −7.9k; V2 26, 9 won, −26.0k. Fell → about zero.
- Holding: 2+ ups ahead → S8 14, 11 won, +48.4k; V2 34, 20 won, +62.0k. Tie → S8 19, 6 won, −3.2k; V2 34, 13 won, −10.7k.
- 10 min: fell over 2% → S8 9 trades −21.3k; V2 8 trades (1 won) −21.7k. Not monotonic otherwise.
- Strength: no relation. PCR step: tiny steps slightly negative, "passed by level" fine. Distance: 60-80 points best (+44.9k / +43.6k), 30-45 worst (−10.2k / −9.3k). Quiet −17.1k (21), moving +61.0k (13).
- Worst pair on both: tie + PCR step under 0.005 (S8 5 trades −18.4k; V2 12 trades −29.2k).

As RULES in the engine the same levels do not carry over: "rose 1%+ in 2 min" gives S8 +84.8k (from +111.8k), S15 +103.4k (from +134.9k), V2 −38.4k, V3 −16.2k; thresholds 0.5/1/1.5/2% swing V2 between −38k and +107k. Requiring a level makes the strategy wait and buy a different trade later. Only "rose 2%+ in 2 min" was even across the four (S8 +109.4k worst day −1.5k on 26 trades; S15 +122.7k / −1.4k; V2 +107.2k / −3.6k; V3 +111.0k / −4.1k), but its neighbours at 1% and 1.5% are not: treat as a paper-test idea, not a finding.

## Built: S16_HYBRID_GROWTH = S15 + the 2% rule (15 Dec 2026, user: "yes build S15 with the 2% rule as paper only")

- `s15_hybrid.py` now runs for every id in `cfg.HYBRID_STRATEGY_IDS` through a `Variant` (id, params, signal prefix, `min_wall_growth`); `s16_hybrid_growth.py` is the variant with `S16_MIN_WALL_GROWTH = 0.02` (wall OI over the last 4 snapshots). Registered as an experiment of S15, so the day report compares them and its P&L stays out of the combined total. Engine/replay/service use the id tuple. Frontend: S16 gets S15's exit text plus the entry rule.
- Checks: S16 through the engine = the researched rule exactly (26 trades, +122,730, worst day −1,424, days up/down 7/1); with the rule at 0 it is trade for trade S15; all 496 trades of the 18 existing strategies identical to HEAD; 578 tests (11 new; 11 of 12 deliberate breaks caught, the 12th is the float boundary at exactly 2%).
- Rule moved: 1% +103.4k (worst day −20.7k), 1.5% +128.4k (−1.4k), 2% +122.7k (−1.4k), 2.5% +107.0k (−0.4k), 3% +77.9k (−7.2k). S15 as built +134.9k (−10.1k).
- Paper only. Not built at the same time: V6 (V3 + "a tie is not enough"), PCR window fix.

## Built: S17_STEADY_WALL = V3 + the 10-minute rule (15 Dec 2026, user: "this also build as a new strategy for paper")

The user pasted the row "Not after a 2%+ fall in 10 min: S8 +87,014, S15 +1,16,630, V2 +1,17,672, V3 +1,67,995". Built on V3, the base where it did best (the rule made S8 and S15 worse); told the user so.
- `s17_steady_wall.py`: V3's entry loop, then `entry_block`: no fade when the faded wall's OI fell more than `S17_MAX_WALL_FALL` (0.02) over `S17_WALL_FALL_STEPS` (20) snapshots; under 10 min of history it does not block. V3's exits via `s1v3.start_bounce_wait`. Registered as an experiment of S1_FADE compared with V3. Frontend: page text, wall side, signal labels (also the missing S15/S16 labels).
- Checks: S17 through the engine = the researched rule exactly (63 trades, +167,995, worst day −15,224, days up/down 9/1); rule off = V3 trade for trade; all 523 trades of the 19 existing strategies identical to HEAD; 589 tests (9 new; 9 deliberate breaks all caught).
- Where the gain is: +73.7k over V3, of which 8 Dec +28.8k and 11 Dec +40.4k; 5 days unchanged; 3 Dec −2.7k.
- Settings moved: fall limit 1% +103.0k, 1.5% +169.9k, 2.5% +163.4k, 3% +167.1k, 4% +124.1k (a plateau from 1.5% to 3%). Window 5 min +122.5k, 8 min +122.6k, 10 min +168.0k, 12 min +81.3k (below V3), 15 min +107.0k: the result leans on the 10-minute window.
