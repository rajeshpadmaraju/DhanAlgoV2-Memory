# Volatility / option-chain scenarios, chosen on 2022-24, tested on 2025 and 2026 (21 Dec 2026)

After the indicator searches found nothing, the user asked me to make my own scenarios from other inputs (OI, option
chain, volatility, exits) and backtest them. `research/vol_scenarios_2026-12-21/` (extract.py, analyse.py, robust.py,
results.txt, results_robust.txt). 1-minute option history, 1,216 days 2022-2026, 650 qty, charges + 0.2% slippage per
fill (0.5% stress). Decision on the previous minute's close, trade at the minute's close.

630 scenarios in three families, selection on 2022-2024 ONLY (t >= 2, positive in 2+ of 3 years, 40+ trades):
- 47 chosen (luck alone: ~14). **27 of the 47 stay positive in both 2025 and 2026**, all 27 also at 0.5% slippage.
- Buy the straddle: 0 chosen (buying volatility loses everywhere; 2025 −7,191 per day).
- Sell the ATM straddle (180 scenarios): 37 chosen, 25 hold. Without a stop it earns nothing (tails: worst −267k);
  with a stop on each leg it is positive. Best: **expiry day, 09:20 to 15:10, 25% stop per leg**:
  2022 +6.9k, 2023 +3.2k, 2024 +6.1k, 2025 +7.9k, 2026 +10.8k per day (10 lots), 8 of 8 quarters of 2025-26 positive.
- Direction (360): 10 chosen, 2 hold: at 11:00 (and 10:00), high put-minus-call IV skew -> buy CE, low -> buy PE, hold
  to 15:10: 22-24 +5,371 (t 2.8), 2025 +1,717 (t 0.7), 2026 +7,648 (t 2.0). OI ratio and price-move signals fail later.

Stress test of the expiry-day straddle (robust.py; slippage 0.5% or 10 paise per fill):
- Stop filled at the next minute's close: 22-24 +6,209, 2025 +5,388, 2026 +7,520 per day; total +16.3 lakh over 259
  expiry days; worst day −54,749; deepest fall from a peak −1.42 lakh (2025).
- Stop filled at the minute's HIGH (worst case): +546 / +2,752 / +5,736: still positive, but thin in 2022-24.
- Stop 15-30% all positive every period; 40-50% weaker after 2024; no stop: nothing.
- **Entry time matters a lot: 09:20 +6.2k, 09:30 +1.8k, 09:45 +1.0k (2022-24).** So part of the 09:20 figure is the
  opening minutes' rich premium; a real result is more likely +1k to +5k a day per 10 lots than +6k to +10k.
- Both legs get stopped on ~45% of the days. Naked short: about ₹1.3-1.6 lakh margin per lot; wings (hedge) are not
  testable on this data (strikes beyond ATM±10 missing, see r-strategies correction).

Status: the first thing in all these studies that was chosen on old years and held on two new ones. NOT proven for
live: depends on stop fills, not checked against our own tick recordings, needs margin and is option SELLING (the user
buys). Proposed to the user: paper only (needs a two-leg paper strategy like S6's engine), and check fills on recorded
expiry days (8, 15 Dec) first. The skew direction signal is the second lead, paper only.

## Fill check on our own recorded expiry days (8 and 15 Dec; recorded_check.py, results_recorded_check.txt)
Sold at the recorded bid, bought back at the recorded ask, stop seen on the leg's ticks, filled at the next 30 s chain's ask.
- Prices agree: the history's minute bars match our ticks; spreads at 09:20 are 0.05-0.20 on ₹50-80 options.
- Stops fill 1.9% to 6.4% past the stop price (3 stops seen), i.e. about the "next minute's close" assumption.
- 8 Dec: recording +16,495; history +14,107 to +16,721. Matches.
- 15 Dec: recording −24,740 at 09:20:21, history +44,547. Cause: the history enters at the END of the 09:20 minute
  (≈09:21:00). On our recording entry 09:20:00-09:20:30 gives −24k (both legs whipsawed out 09:21-09:25), entry
  09:21:00 gives +42,728, 09:21:30-09:25 +26k to +29k. So a single day swings ±₹65k on 40 seconds of entry time.
- Meaning: fills are realistic, the backtest is not flattered by prices; but day results are very noisy, two days prove
  nothing either way, and the paper rule must enter at 09:21:00 exactly as tested. Still paper only.

## Entry minute, all 259 expiry days (entry_minute.py, results_entry_minute.txt)
The user asked whether entering at 09:20 instead of 09:21 (or a late order) loses money. Entry at the end of every
minute 09:16-09:31, 25% stop, stress fills: every minute is positive over the five years. 09:20:00 +5,147 a day,
09:21:00 +6,294, 09:22-09:28 +4,955 to +5,445 (t 3.1-3.5), 09:30 +3,335, 09:31 +1,936. 2025-26 alone: +1,006 to
+7,281 except 09:17 (−1,763). So a delay of seconds or a few minutes costs nothing on average; 15 Dec was one day's
luck. The edge fades after about 09:30.

## Built as paper strategy E1_EXPIRY_STRADDLE ("E1 Expiry Straddle"), 21 Dec 2026
The user: "build it as a paper strategy and name it differently". Committed (backend ca3662c, frontend 47f93d8) and deployed 21 Dec 04:43 IST; first expiry day for it: Tue 22 Dec.
- Backend `app/modules/strategies/e1_expiry_straddle.py` (rules + evidence in its header), config `E1_*`, registered in
  STRATEGY_REGISTRY (kind "Option selling", not an experiment), member of S6_FAMILY_IDS (charges, margin, legs, not
  replayable in the Replay tab), engine `_detect_e1` + its own exit in `_monitor_positions`, replay DETECTORS.
  Not in the live broker's SUPPORTED_STRATEGIES.
- Rules: expiry day only (snap.expiry == today), first 30 s check from 09:21:00 to 09:29, sell ATM CE + PE at the bid,
  leg stop = sale price × 1.25 on the leg's last price, stopped leg bought back at the ask (kept in
  exit_levels ce_closed / pe_closed), rest bought back at 15:10. One trade a day. Checked every 30 s (no tick stops).
- Tests: tests/test_e1_expiry_straddle.py (9); 1,112 pass in all. Real engine on our recordings (scripts.replay,
  10 lots): 8 Dec +23,512, 15 Dec +42,684, 16 Dec (not expiry) no trade: same as the manual replays at 09:21.
- Frontend: strategy page shows E1 with the sellers' legs and payoff plus an "E1 rules" panel with each leg's stop
  (S6's VIX / regime / exit monitor hidden); charges.ts SELLERS; exit label "Both legs stopped".
- 2026 by month (history, 25% stop filled at the next minute's close, 10 lots): Jan −1k, Feb +166k, Mar −82k,
  Apr +88k, May +61k, Jun −3k, Jul +3k, Aug +51k, Sep −48k, Oct +35k, Nov +73k, Dec +34k; 30 of 50 days won, +3.76 lakh.
