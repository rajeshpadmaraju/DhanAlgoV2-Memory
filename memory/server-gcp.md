# DhanAlgo server on Google Cloud (since 2026-12-06)

The backend moved from the MacBook to a VM in the user's **personal** Google Cloud project (free trial, credits until 2027-03-07). The company uses AWS only; GCP is personal, and the user gave Claude full permission to manage it.

## Setup
- VM `dhanalgo`: e2-medium (2 vCPU, 4 GB), Ubuntu 24.04, asia-south1-a (Mumbai), 30 GB disk, reserved static external IP `dhanalgo-ip` (register as Dhan primary static IP).
- Firewall: SSH (22) only; RDP rule deleted; backend binds 127.0.0.1:8000, never public. fail2ban, chrony, unattended-upgrades on. Clock Asia/Kolkata.
- Redis local (127.0.0.1). Python 3.12 venv. Code at `/home/dhanalgo/DhanAlgoBackendV2`, copied by rsync from the Mac checkout (`.env`, `data/`, `logs/` stay on the server).
- Budget alert ₹3,000/month on the billing account.

## Operating
- From the Mac: `scripts/remote.sh status | start | stop | restart | logs | report | token | deploy [--force] | pull-data | tunnel | ssh`.
  - `token`: paste the daily Dhan token, hidden, straight into the server's `.env`.
  - `deploy`: rsync + pip + tests; refuses 09:00–15:35 IST on weekdays without `--force`; a running backend needs `restart` to pick it up.
  - `tunnel`: `localhost:8000` on the Mac → server backend, for the frontend.
  - `pull-data`: recordings and reports → `data/server/` on the Mac.
- On the server: `scripts/server.sh` (systemd unit `dhanalgo-backend`; timers `dhanalgo-autostart` 09:05 and `dhanalgo-autostop` 15:35 Mon–Fri IST; auto-start skips NSE holidays and an expired token; auto-stop writes the daily report).
- The Mac launchd schedule is OFF (only one backend may run). `scripts/backend.sh start` on the Mac is the fallback if the server is down.

## Verified 2026-12-06 (Sunday)
212 tests pass on the server. A full start took 10 s to healthy, connected the Dhan feed (NIFTY tick received), loaded all six strategies, live trading disabled, ~490 MB RAM.

Startup had been ~5 min on the VM because the instrument loader used `DataFrame.iterrows` and per-row date parsing; changed to `to_dict("records")` + cached expiry parse (identical 221,032 instruments, 24 s → 1.3 s on the Mac).

## Dhan token renewal (unverified, timer OFF)
- `GET /v2/RenewToken` returns a new 24 h token and **invalidates the old one**. The first attempt on 2026-12-06 did not parse the reply, so the new token was lost and the pasted token stopped working.
- `server.sh renew-token` now keeps the raw reply in `logs/renew-last.json`, finds the token in any reply shape, validates it, then swaps it in.
- The daily renewal timer (08:50, 15:40) stays OFF (`server.sh renew-on` / `renew-off`) until one manual renewal has worked. Never renew while the backend runs.
- Until then: paste a fresh token each trading morning before 09:05 with `scripts/remote.sh token`. A token pasted the afternoon before expires mid-session.
- Alerts: Telegram (TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID in the server .env, mode 600). See live-trading.md.
- Deploy flow (2026-12-06): commit on Mac → `scripts/remote.sh deploy` (refuses uncommitted changes and market hours; runs server tests; writes logs/deployed.txt) → `remote.sh status` shows the deployed commit and warns if the running backend predates the deploy. Server is a copy (rsync), not a git checkout. First tracked deploy: ea146eb.

- 2026-12-10 01:26 IST: deployed backend commit cf7c231 (317 server tests passed). Brings to the server: rule 8 manual mode (686e61e), Telegram commands (5838b28, `TELEGRAM_COMMANDS_ENABLED=true` in server .env), S1_FADE_V3 paper with changes 1+2 (93a729b, cf7c231), `data/server/` git-ignored. Live settings unchanged: S1_FADE_V2, 20 lots, ₹40,000 cap; funds ₹3,38,792; token valid to Fri 11 Dec 01:03.
- 2026-12-10 23:28 IST: server `.env` `LIVE_MAX_DAILY_LOSS` 40000 → 20000 (user rule: day stop ₹1,000 per lot; 20 lots). Backup `data/backup/env-before-day-stop-2026-12-10`. Service was stopped; read at the 11 Dec 09:05 start. Code on the server still cf7c231 (V4, V5, S8, context and the paper day stop are not deployed yet). New runtime folder once deployed: `data/context/` (days.json, context-DATE.jsonl).
- 2026-12-11 03:49 IST: deployed backend 36b6ef5 (V4, V5, S8 + market context, day stop ₹1,000/lot, S7 ₹2,000). Live switched to S8_ADAPTIVE, 10 lots, LIVE_MAX_DAILY_LOSS 10000 (backup env-before-s8-live-2026-12-11). New runtime folder data/context/.
- 2026-12-15 01:52 IST: deployed backend 0ad1a09 (S9-S14 lab strategies, S15_HYBRID, signal audit of the wall fades); 565 tests passed on the server. Code before it saved as data/backup/code-before-s9-s15-2026-12-15.tgz. Started 01:53 with the new token (valid to 16 Dec 01:51): no start-up errors, 18 strategies listed, pre-flight all passed. Live unchanged: S8_ADAPTIVE, 10 lots, day stop 10,000.
- 2026-12-15 02:40 IST: deployed backend cd778f9 (S16_HYBRID_GROWTH, S17_STEADY_WALL); 589 tests passed on the server; restarted 02:40, 20 strategies listed, pre-flight all passed. Previous code saved as data/backup/code-before-s16-s17-2026-12-15.tgz. Live unchanged: S8_ADAPTIVE, 10 lots, day stop 10,000.
- 2026-12-16 01:04 IST: deployed backend 660ddcb (5% live buy limit for expiry-morning trades); 596 tests passed on the server; restarted with a new token. Live: S8_ADAPTIVE, 5 lots, day stop 5,000.
- 2026-12-16 ~02:00 IST: deployed backend 1dfb2a5 (records the feed's OI to `oi-DATE.csv.gz`, observation only); 598 tests passed; restarted. Live unchanged: S8_ADAPTIVE, 5 lots, day stop 5,000.

- 2026-12-25 09:08 IST (NSE holiday, `deploy --force`): deployed backend 0f60ee9 (B1-B9 Bollinger Bands paper strategies); 1295 tests passed on the server; restarted, all nine listed under `/api/v1/strategies/group/bollinger`. Previous code saved as data/backup/code-before-0f60ee9-2026-12-25.tgz. Live unchanged: S8_ADAPTIVE, 5 lots, day stop 5,000. The saved token had expired at 03:47: a new one is needed before Mon 28 Dec 09:05.
- 2026-12-25 06:49 IST: Ubuntu's automatic security updates restarted the running backend twice (libc6); it came back by itself.

## The token of a running backend (live on the server since 24 Dec 2026, 3e07cf2)
- **What went wrong on 23 Dec 2026:** the backend started at 09:05 with the previous day's token. A new one was pasted at 09:51, but a running backend kept the token it had started with. From 10:30 Dhan answered 401 to every option-chain call: no strategy ran for the rest of the day and no alert came. `status` said "valid" because it checked the token in `.env`, not the one in use.
- **Fix** (`app/core/dhan_token.py`, wired in `app/main.py`): `.env` is looked at twice a second. A new token is tried on Dhan's `/profile` (must be the same account), then given to the data client, the live order client and the price feed, without a restart. A token that does not work is told once and the old one stays.
- **Messages:** Dhan refuses the token (at once, then every 10 minutes in market hours); the token ends before 15:30 today (at the start and 15 minutes before); requests refused although the token is valid; new token in use.
- `scripts/remote.sh token` now also starts a stopped backend (Mon-Fri 09:05-15:30, not on a listed holiday), with the same checks as the 09:05 start. `server.sh status` shows both the saved token and the one in use (`GET /health/token`).
- Halted live buys stay halted after a new token: press Resume.
- Deployed 2026-12-24 ~04:05 IST (1215 server tests passed); previous code in `data/backup/code-before-token-keeper-2026-12-24.tgz`. Checked on the server against the real Dhan with the backend stopped; the first switch in a running backend is still to be seen.
- `scripts/nse_holidays.txt` has no dates in it (found 24 Dec 2026), so the server also starts on NSE holidays.
