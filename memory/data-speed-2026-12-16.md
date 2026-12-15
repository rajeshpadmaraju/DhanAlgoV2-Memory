# How fast is the data, and would faster help? (16 Dec 2026)

Measured on recordings of 11, 14, 15 Dec and the live ledger (research/data_speed_2026-12-16).
- Live feed: NIFTY about 10 updates/s, options about one per 0.8 s per contract, both within about 1 s of the trade time. Network server to Dhan 1.8 ms ping, 50 ms per request. Server load about 2-10%.
- Option chain every 30 s by our own choice (`ENGINE_INTERVAL_SEC`; Dhan allows one per 3 s). Volume is new at every check, but per-strike OI changes only every 61 s (median; 49% of 30 s checks see no change). So OI is slow at the source, and polling faster cannot make it fresher than about a minute.
- Decision: 1.5 s median (90% under 2.2 s) from the start of a check to the buy order; Dhan accepts in 0.12 s, fills in 0.54 s.
- Worth of acting earlier (option price N s before our own entry/exit, per trade at 10 lots): fades −100 to +240, better about half the time = nothing reliable; momentum entries +630 (10 s) to +1,100 (25 s) on 9 trades, but the live-price test of 15 Dec showed false breaks cost more than that. Wall-collapse exits earlier: no gain.
- Unknown: the live feed also sends OI packets (code 5) for subscribed options; they are parsed but not recorded, so whether they are fresher than the chain is not measured. Proposed: record them for a few days (observation only).

## Recording the feed's OI (built 16 Dec 2026, observation only)

User asked for it. `tick_recorder.py` now also writes `data/recordings/oi-DATE.csv.gz` (recv_ms, sid, oi in lots): one line each time a contract's OI changes in the live feed (packet code 5). No strategy reads it. To be committed and deployed by the user. After 2-3 recorded days: compare, per strike, when a value first appears in the feed and in the chain snapshots (`points[].ce_sid/pe_sid`), and how often the feed's OI changes (chain: every 61 s).
