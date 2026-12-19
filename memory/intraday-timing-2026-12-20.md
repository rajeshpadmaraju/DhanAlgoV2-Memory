# When does NIFTY move? Level 1 of a new strategy (20 Dec 2026)

User asked for a completely new strategy, step by step. Level 1: from the 2025 and 2026 data, which part of the day has the quick moves an option buyer can catch. Level 2 the user will give next. `research/intraday_timing_2026-12-20/` (`study.py`, `results.txt`), 1-minute history (spot = NIFTY at the end of each minute; ATM option closes), 235 days of 2026 and 247 of 2025.

## Findings (same in both years)
- Moves are biggest 09:15-10:00: 09:15-09:30 averages 42 points (2026) / 38 (2025), and 48% / 43% of those windows move 0.15% or more. 09:30-09:45: 32 / 29 points. After 10:30 a 15-minute window moves only 16-20 points; 11:00-13:30 is the dullest; a small rise again 14:30-15:00.
- NIFTY is choppy at every hour: net move is only about 26-28% of the path travelled (efficiency 0.24-0.29), the same at every time.
- A strong 5-minute push (0.10%+) does NOT predict the next 10 minutes: it continues about 50% of the time in every window, average follow-through about 0%.
- Buying the ATM option with the push and holding 10 minutes (0.5% cost each side): negative in most windows; no window positive in both years. Fading the push: only 14:00-14:30 positive in both years, and that comes from expiry days (small samples).
- Expiry days swing very hard after 13:30 (+/- 10-60% per 10 minutes); averages there rest on a few days.
- So: 09:15-10:30 is where the movement is (most room for an option buyer). A direction rule from price alone does not work; level 2 must find WHAT tells the direction.
