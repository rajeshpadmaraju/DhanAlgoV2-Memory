# Historical option data for backtests (16 Dec 2026)

**Dhan's own history works with the existing account** (read-only call, no extra payment asked): POST https://api.dhan.co/v2/charts/rollingoption, securityId 13, instrument OPTIDX, expiryFlag WEEK, expiryCode 1 (nearest; 0 is refused), strike "ATM", "ATM+1" ... "ATM-10", drvOptionType CALL/PUT, interval "1", requiredData open/high/low/close/iv/volume/strike/oi/spot. At most 2 calendar days per call worked (3+ gave DH-905, although some documentation says 30). Tested back to 20 Dec 2021.
- Strikes are relative to spot and change with it; each row carries the real strike, so ATM±10 rebuilds fixed-strike series for strikes near spot (14 Dec: 19 strikes, 25450-26350, complete for the day).
- Check on 14 Dec against our recording (11,776 comparisons, strikes within 200 points): our price was inside the same minute's high-low 100% of the time; OI/65 equals ours exactly for half the rows and the previous minute's for the rest (median difference 0.011%). So the OI of a minute row is the value at the END of that minute: a backtest may use a row only after its minute has closed.
- 42 calls for a full day took 12.7 s: about 1 hour per year of data, outside market hours (the same rate limit serves live trading).
- Limits: 1-minute rows (we decide every 30 s), no bid/ask, OI in samples of 2021-2024 changed on only about half the minutes, lot size and expiry weekday changed over the years.
Paid vendors seen (claims not verified): optionsdata.shop, NIFTY options 1-minute with OI ₹2,999 per year or ₹7,249 for 3 years; 1-second ₹5,999 per year, ₹21,999 archive; legal entity not stated, no refund after download. TrueData / GlobalDataFeeds not checked. Not needed while Dhan's works.
Proposed: download 2025-2026 first; find ideas on one part, judge them on a part never looked at.

Download of 1 Jan 2025 - 15 Dec 2026 started 16 Dec 01:55 (user: "yes, start downloading 2025 and 2026 now") on the server: script research/history/download.py, copy in `data/history/` there, output `data/history/nifty_1m/DATE.csv.gz`, log `data/history/download.log`. Resumable; stops itself from 08:45. 15 Dec 2026 was not published yet at that time (delete its `.empty` mark to retry).
Plan: retest the existing strategies; look for ideas on 2025 only; judge them on 2026 once.
- 16 Dec 02:37: the first run stopped at 5 Jan 2026 after 231 days (Dhan kept refusing one series; the script then gave up). 2026 is complete apart from that day. Script now waits longer on 429 and skips a failing day; resumed 03:28.
