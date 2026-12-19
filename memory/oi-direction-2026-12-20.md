# Does OI build-up between 09:15 and 10:30 tell the direction? Level 2 (20 Dec 2026): NO

User's level 2 after the timing study (`intraday-timing-2026-12-20.md`). `research/oi_direction_2026-12-20/` (`study.py`, `results.txt`, `longer.py`, `results_longer.txt`). 1-minute history, ATM-5..ATM+5 strikes, every minute 09:30-10:30, 2026 (cut points made on 2026) and 2025 (same cut points).

- Writing balance (PE OI added - CE OI added) over the last 15 min: right 49-52% (2026), 48-55% (2025) over the next 15 / 30 min; the option trade on it loses 0.6-1.9% per trade in 2026. The 2025 "strong down" fifth was right 55% but its option trade still only +0.97%.
- Writing balance since 09:15: right 47-59%, inconsistent between years (2026 strong-CE-written 55-59%, 2025 48%); option trade negative everywhere.
- ATM CE / PE build-up type (long, short, covering, unwinding) agreeing: right 50-53%; option trade -0.4% to -1.8%. The common pairs (CE long / PE short) just mirror NIFTY having moved, i.e. momentum, which already failed in level 1.
- Longer horizon, balance since 09:15 read at 09:45: to 12:00 right 64% in 2026 but 54% in 2025; to 15:15 58% / 56%. 2026's figure fits its falling year (CE written days fell 24-58 points); not stable. At 10:15: 51-55%.
- Conclusion: near-money OI change does not predict NIFTY's next 15-30 minutes in this window. Matches the earlier wall / OI strategies losing over 2 years.
