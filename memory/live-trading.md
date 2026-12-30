# Live trading on Dhan (real orders) — built 2026-12-05, NOT yet enabled

The user decided on 2026-12-05 to take S1 version 2 (`S1_FADE_V2`) live on Dhan, planning 5 lots per trade from Monday 2026-12-07. Before this the backend had no order code at all (paper only). The live layer below was built that day. It is **off by default** and has never placed a real order.

## How it works

- The strategy engine stays the brain. It decides entries and exits exactly as in paper trading. When a trade belongs to `LIVE_STRATEGY_ID` it also tells the live broker, which places the real orders and keeps its own ledger. The paper trade and the real position are separate records.
- Only one strategy is live. All others stay on paper. Replay and tests have no broker, so they cannot place orders.
- **Entry:** one LIMIT BUY at ask × 1.01 (fills at the market price, never above the limit). If not filled in 5 s it is cancelled and the trade is skipped live (the paper trade still runs). Entries are never retried.
- **Exit:** LIMIT SELL at trigger price −1.5%, then −5%, then a MARKET order (3 s per step). An exit that does not complete is retried on every engine tick (30 s) until the position is flat.
- **T1 partial:** sells the same share of live lots as paper, rounded down (5 lots → 2 lots at T1, 3 later).
- **Product type:** INTRADAY, so Dhan's own square-off before the close is a backstop.

## Files (backend)

- `app/core/dhan_orders.py` — order API client (place, cancel, get order, get by correlation id, positions, funds, profile, static IP).
- `app/modules/live/broker.py` — `LiveBroker`, the ledger and all the safety rules.
- `app/modules/live/service.py`, `router.py` — wiring; `GET /api/v1/live/status`, `POST /api/v1/live/halt|resume|flatten`.
- Engine hooks in `strategies/engine.py` (shared code, all no-ops when `live_broker` is None): `_enter_trade` → `on_entry`; `_price_exit` T1 → `on_partial`; `_close` → `on_exit`; `process_snapshot` / `run_tick` → `on_tick`.
- `scripts/live_preflight.py` — read-only morning check (token, static IP, funds, open positions, settings).
- Ledger on disk: `data/live/state-DATE.json` and `data/live/events-DATE.jsonl` (every order request, response and fill). `touch data/live/HALT` blocks new entries.
- Tests: `tests/test_live_broker.py` (46 tests) with `tests/fake_dhan.py`, a simulated Dhan order API.

## Settings (`.env`)

`LIVE_TRADING_ENABLED` (false), `LIVE_STRATEGY_ID` (S1_FADE_V2), `LIVE_LOTS` (1), `LIVE_MAX_LOTS` (5), `LIVE_MAX_ENTRIES_PER_DAY` (20), `LIVE_MAX_DAILY_LOSS` (10,000, from real fills), `LIVE_PRODUCT_TYPE` (INTRADAY), `DHAN_ORDER_BASE_URL` (production; `https://sandbox.dhan.co/v2` with a sandbox token for a dry run).

## Safety rules the broker enforces

1. No order unless enabled and the trade is the live strategy's.
2. Never sell more than was really bought and is still held.
3. An order whose reply was lost is looked up by correlation id (`{trade_id}-B1`, `-S1`…), never resent.
4. One working order per position; a new one only after the last is final.
5. Entry blocked when: halted, HALT file, not enough cash, funds unreadable, another live position open, daily entry cap, daily loss cap, lots above the ceiling, quantity above 1,800, after 15:10.
6. Halts (entries stop, exits continue) on: expired token, an order that will not become final, an incomplete exit, ledger ≠ Dhan positions, internal error. A halt stays until `POST /live/resume`.
7. 15:10 square-off of anything still held; a live position whose paper trade is gone is sold.

## What the tests cover (all pass, 206 in the whole suite)

Payload matches the Dhan docs; tick rounding; disabled = zero HTTP calls; other strategies place nothing; buy not filled / partly filled / rejected / refused; no cash; funds unreadable; lost reply with the order placed (no duplicate); lost request; expired token; halt and HALT file; one position at a time; daily caps; size guards; exit ladder down to market; rejected sells; partly filled sell; T1 partial then rest; duplicate exit signal; exit while the buy is working; lost reply on a sell; exit during token expiry and network outage (retried until flat); sell that cannot be cancelled; orphan position; square-off; reconcile match and mismatch; restart with an open position and with a buy in flight; events on disk without the token; new day; flatten; 40 random failure sequences never leave the account short; engine V2 trade → real orders while V1 places none; engine T1 on a live tick.

## Not proven / open (as of 2026-12-05)

- **Never run against real Dhan or the sandbox.** Field names come from the docs export read on 2026-12-05. Unverified in practice: status after cancelling a partly filled order, whether MARKET option orders are accepted from the API, `GET /profile` field names, error when the IP is not whitelisted.
- **Static IP is mandatory for order APIs** (set on Dhan, locked 7 days). The machine's public IP on 2026-12-05 looked like a normal broadband address. The token had expired, so the account's whitelisted IP, funds and segments could not be checked.
- **No exchange-side stop.** If the laptop, network or Dhan API is down, an open position has no protection until it comes back (4 Dec had an 18-minute network drop). Options: Dhan P&L-based exit (`POST /pnlExit`), or a resting stop-loss order.
- No frontend view of the live ledger. Daily report does not include live fills.
- Token lasts 24 h; `GET /RenewToken` exists but is not used.
- V2's 30-point rule was found on 4 days of data and has not run live even on paper.

## Decision 2026-12-06: laptop + BHIVE office WiFi, no cloud server

The user cannot pay for a server. Live trading will run on the MacBook from the BHIVE coworking space in Bangalore, whose WiFi has a static IP; the user will be there 09:15–15:30 on live days with the laptop awake. Risks explained and accepted: the IP is shared by everyone at BHIVE (Dhan wants a unique IP per person; it may be refused if another member registered it), it may change on an ISP failover, and no live trading is possible away from BHIVE.

Added for this setup (2026-12-06):
- **Network check before every live entry** (`LIVE_CHECK_IP`, default true): compares this machine's public IP (api.ipify.org) with Dhan's `GET /ip/getIP` primary/secondary; cached 60 s. Not on the whitelisted network, nothing whitelisted, or check failed → entry skipped (fail closed) and an urgent alert. Exits are never blocked by it.
- **Mac notifications** (`osascript`): live entry, live exit with P&L, and with a sound for halts, failed exits and blocked entries.
- 6 more tests (212 total pass).

User steps: confirm the BHIVE IP is stable (api.ipify.org morning/midday/afternoon on several days, ask BHIVE IT about failover); register it as Primary in Dhan web (locked 7 days); daily token; `scripts.live_preflight`; then `LIVE_TRADING_ENABLED=true`, `LIVE_LOTS=1`.

**Update 2026-12-06:** Dhan rejected the BHIVE office IP as "IP address already in use" (another member registered it). The office route is not possible; live trading needs a dedicated static IP (free/low-cost cloud VM, or a home-broadband static IP add-on). Until then Monday runs paper only.

**Update 2026-12-06 (afternoon): server on Google Cloud.** AWS sign-up stalled on India identity verification, so the user chose the Google Cloud free trial (₹27,732 credits until 2027-03-07). Plan: one VM in asia-south1 (Mumbai), e2-small or e2-medium, Ubuntu 24.04, reserved static external IP registered in Dhan, firewall SSH only (no RDP, port 8000 never public). Access by a dedicated SSH key only. When the GCP trial ends (March 2027) either upgrade or move (AWS credits last until June 2027; Oracle Always Free after that); use Dhan's secondary IP slot to migrate without downtime.

## Recommended path (given to the user 2026-12-05)

1. Sandbox dry run of the order path.
2. Monday: pre-flight, then live with 1 lot, not 5; watch the first trade's fills against the ledger.
3. Raise to 5 lots only after a clean day and after V2 has shown itself against V1.

## Live trading ENABLED (2026-12-06, user's explicit instruction)

- Server `.env`: `LIVE_TRADING_ENABLED=true`, `LIVE_STRATEGY_ID=S1_FADE_V2`, `LIVE_LOTS=1`. Only S1 version 2 sends real orders; S1 V1, S2, S3, S4 and S6 stay paper (still 10 lots, limits off).
- Pre-flight on the server: token valid until 2026-12-07 15:26, static IP whitelisted (8.234.78.39 = server), F&O active, no open positions. Funds were ₹0 at the time (user adding funds); with no cash the broker skips every entry.
- First live session: Monday 2026-12-07 (auto-start 09:05). First-ever real orders: compare Dhan app fills with `GET /api/v1/live/status` / `data/live/` on the server.
- 2026-12-06: Telegram alerts connected (bot @rajesh_dhanalgo_bot, private to the user). `app/core/telegram.py` sends in a background thread (never blocks orders, never raises, token never logged). Urgent 🚨: halt, failed exit, entries blocked. Normal: each live entry/exit, "LIVE is ON" at startup. `server.sh notify` (09:05 start / 15:35 report / token expired) also goes to Telegram. Setup: `scripts/remote.sh telegram` (hidden token input; `scripts/telegram_setup.py` finds the chat, saves TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID in the server .env); `remote.sh telegram-test`. Tests blank the Telegram settings (conftest) so they never message the user. Verified end to end on the server.

## 2026-12-07: selling by hand in the Dhan app (commit c7f220d, deployed 06:44 before the first live day)
- Before every sell, and in the 60 s reconcile, the broker reads Dhan `GET /positions`. If Dhan holds less than the ledger, the difference is recorded as an `OUTSIDE` SELL order (status TRADED) on the oldest open position: never sold again (no naked short), position closed with exit_reason `sold_outside` (frontend label "Sold in Dhan app"), Telegram note, NO halt. Part sold: the algo sells only the rest.
- Price of the hand sale: Dhan `daySellValue/daySellQty` (fallback `sellQty×sellAvg`) minus the algo's own sells; otherwise the ref price, marked "estimated". Field names confirmed by a second review against the DhanHQ docs/SDKs; still to be seen on a real account (first hand sale: check the price is not "estimated").
- Guards: no Dhan row for the contract ≠ sold (keeps managing it, reconcile flags mismatch); shortfall must persist on two reads `outside_confirm_sec` (2 s) apart (Dhan lagging a fresh fill); positions API failure → sells as before. Still halts: Dhan holds MORE than the ledger, or short.
- Before this fix, a hand sell + later strategy exit would have sent a SELL for a position no longer held (option writing). Rule for the user anyway: exit early through the Live page "Sell everything" / `/live/flatten`, not the Dhan app.

## 2026-12-08: 10 lots from today (user's decision)
- First live day 7 Dec (1 lot): 9/9 entries and exits filled on the first limit order (~0.5 s confirms), live +₹1,950 gross (~+₹1,388 net) vs paper-equivalent +₹1,411: live beat paper by ₹539.
- User asked for 10 lots from 8 Dec. Server .env: LIVE_LOTS=10, LIVE_MAX_LOTS=10, LIVE_MAX_DAILY_LOSS=20000 (was 1 / 5 / 10000; backup data/backup/env-before-10-lots-2026-12-08 on the server).
- Funds: ₹51,474 was too little (a 10-lot trade at ₹80–125 needs ₹54k–84k). The user is adding funds toward about ₹1,00,000. The preflight funds line (₹300 assumed premium → ₹1.95L) will still FAIL; the real per-trade check is qty × ask × 1.01 × 1.02.

## 2026-12-09: 20 lots (user's decision, asked 00:02 IST for the 9 Dec session)
- Server .env: LIVE_LOTS=20, LIVE_MAX_LOTS=20; LIVE_MAX_DAILY_LOSS unchanged at 20000. Backup: data/backup/env-before-20-lots-2026-12-09. Backend was stopped; it picks this up at the 09:05 start.
- Preflight: all PASS except funds (₹1,31,894 available; the preflight assumes a ₹300 premium → ₹3.9L). Real per-trade check = 1300 × ask × 1.01 × 1.02, so funds cover an ask up to ≈ ₹98. On 7 Dec, 6 of 9 entries were above that (₹100–110) and would be skipped; on 8 Dec all were below ₹71.
- A 30% stop on a ₹100 premium at 1300 qty ≈ −₹39,000: one losing trade can exceed the ₹20,000 daily cap (the cap blocks new entries; it does not limit an open trade).
- Same night: user set LIVE_MAX_DAILY_LOSS=40000.
- Day-after-expiry premiums: ATM ask on 2–4 Dec (6–4 days to expiry) was ₹130–234, on 7 Dec ₹76–139, on 8 Dec (expiry) ₹36–71. The funds check skips the whole entry (no lot reduction), so 20 lots at ₹220 needs ≈ ₹2.95L available; with ₹1.32L every early-week entry is skipped (even 10 lots needs ≈ ₹1.47L at ₹220).

## Rule 8: user's waiting SELL order → manual mode (built 2026-12-09 evening, user-specified; NOT yet committed/deployed at writing)
User's instruction: if a sell order is waiting, don't place a new one; alert with the price to sell at; don't execute; monitor the open order and the live price constantly; warn on Telegram on an opposite signal / falling price so the user changes the position manually; after that trade, process next trades as usual.
- `broker._sell`: before any algo sell, `_user_sell_orders` reads GET /orders: SELL orders for the same securityId, not terminal, not the algo's (orderId / correlation tag). Algo sells only `held − waiting` (whole lots); if that is less than wanted → `_hand_over`: `pos.manual=True`, urgent Telegram "Your sell order is waiting: algo NOT selling" with the user's orders, the exit reason/price, and SELL PRICE = best bid now (else exit ref − 1.5%) + what the algo would have sold at. No halt. Order book unreadable → sells as before.
- Race (user order lands after our check, Dhan rejects ours for margin) → after the ladder, re-check orders → hand over instead of halt.
- `_watch_manual` every engine tick (30 s): fills → sold_outside closes it; order price changed → alert; order gone → urgent alert (algo still does NOT sell); price (bid) falls each further 5% (`manual_warn_step_pct`) below the exit price → urgent alert with sell price; 15:10 square-off: order still waiting → one urgent warning, no sell; no order left → algo sells (only exception).
- `on_entry` of the live strategy on the opposite option type while a manual position is open → urgent "Opposite signal" alert. New live entries stay blocked by the existing "another live position is still open" rule until the position closes, then resume.
- Engine passes {sid: (LTP, bid)} for all chain options on every tick (`engine._option_prices`). Position fields: option_type, manual, manual_since, manual_ref, manual_orders, manual_warn_level, manual_squareoff_warned (persisted).
- Tests: tests/test_live_manual_mode.py (20, incl. a 9 Dec replay); FakeDhan: place_in_app / fill / modify / cancel_app_order, GET /orders, RMS rejects a sell that would go short counting waiting sells. Frontend Live page: "Manual (your order)" pill + amber banner.

### Exception to rule 8: the safety sell and Sell now cancel the order first (user decision 17 Dec 2026, "yes, cancel that order automatically and then sell")
State: committed (backend ae0eb73, frontend a07ead8) and deployed 17 Dec 16:06, server tests 812 passed. The backend was off; it is first loaded by the 09:05 start on Fri 18 Dec.
- Which sells: the safety sell, Sell now (page, red bar, Telegram button), /sell, Sell everything; in both modes, also after an S8 signal was handed over. Which orders: every SELL order waiting for that contract in the Dhan app, stop-loss orders too.
- How: the order is taken over into the ledger (`_take_over`, correlation id `-A1`), cancelled, and only after Dhan confirms the cancel is the rest sold, from the price at that moment. What the order sold meanwhile is booked from the order itself. Before selling, the order book's fills are compared with Dhan's positions (`_unseen_app_fills`), because positions can lag and the algo would sell twice.
- Cancel not confirmed after about 7 s: nothing is sold; alert + Mac alarm "NOT SOLD YET", new buys halted (press Resume afterwards), tried again every 30 s and then sold by itself (`must_sell`, survives a restart).
- UNCHANGED BY USER DECISION (17 Dec, asked, answer "no"): S8's own sell in algo mode and the 15:10 sell still wait for the user's Dhan-app order. Do not change or ask again. Known consequence, told to the user: in algo mode there is no safety sell, so such an order leaves the trade without a stop until the user acts (alert with a Sell now button).
- The alerts of rule 8 (handed over, price falling, opposite signal, 15:10 not filled) now carry the Sell now button.
- Side effect to know: if the user also holds the same option by hand, its waiting sell order is cancelled too; only the algo's own quantity is sold.
- Tests: `tests/test_live_cancel_and_sell.py` (43, the fake Dhan allows a double sell there, so one would show). Cancelling a Dhan-app order through the API has not been tried on the real account yet: watch the first one.

## Telegram commands (built 2026-12-09 night, user-approved incl. /sell + confirm)
- `app/modules/live/telegram_commands.py` `TelegramCommands`: long-polls getUpdates (25 s) in the backend; started in `app/main.py` step 12 only when `TELEGRAM_COMMANDS_ENABLED=true` (server .env set true 2026-12-09 23:38, backup data/backup/env-before-telegram-commands-2026-12-09; Mac .env has no line → off; two pollers on one bot → HTTP 409).
- Obeys only TELEGRAM_CHAT_ID; drops the backlog at start-up and any message dated before start (an old /yes never acts).
- /status, /price, /halt (broker.halt "halted from Telegram"), /resume (warns if HALT file), /sell → "Confirm … /yes within 30 s"; any other command cancels; /yes → `broker.sell_now("telegram_sell")`: ladder priced from the latest LTP (−1.5%, −5%, market), forced like square-off, never sells qty under the user's own waiting Dhan order (rule 8), does NOT halt. Cannot buy.
- getUpdates lines are dropped from the httpx log (RedactBotToken filter). Tests: tests/test_telegram_commands.py (18). Frontend exit label telegram_sell.

## 2026-12-10: day stop of ₹1,000 per lot (user rule after the −38.7k day)
- User: "Tighten the daily loss cap to about ₹1,000 per lot (₹5,000 at 5 lots, ₹20,000 if you stay at 20) ... add this to every strategy, including the live ones. This is the rule should be followed."
- Server `.env` the same night: `LIVE_MAX_DAILY_LOSS=20000` (was 40000; backup `data/backup/env-before-day-stop-2026-12-10`). Lots unchanged at 20 (the user did not answer the suggestion to cut to 5). In force from the 11 Dec 09:05 start, with the deployed code cf7c231.
- Code (in the working tree at writing, to be committed by the user and deployed): `LiveConfig.day_stop_per_lot` (from `DAY_STOP_LOSS_PER_LOT`, default 1000) and `daily_loss_cap` = min(`LIVE_MAX_DAILY_LOSS`, per-lot × `LIVE_LOTS`), so the cap follows the lots by itself (5 lots → 5,000). `_entry_block` uses it; when a close crosses it: urgent Telegram "Live day stop reached", event `day_stop`; `/status` and the Live page show the stop. It blocks new buys only; it is not a halt (exits, /sell, square-off work).
- What it would have done on 10 Dec (real fills, gross: +3,650, −17,690, −14,940, +2,239, +1,586, −2,658, −7,257 = −35,071):
  - live cap of 20,000 alone (old code + the new .env value): crossed after trade 3 (−28,980); trades 4-7 (−6,090 together) not taken → **−28,980**. The cap stops new buys after it is crossed; it does not limit the day to 20,000.
  - with the new code deployed the paper V2 (10 lots, stop ₹10,000) stops after its second trade (−15,224 on paper), and live only mirrors paper entries, so live also stops after trade 2 → **−14,040**. Two stops therefore govern live: the paper strategy's (on paper fills) and the broker's (on real fills), whichever comes first. Told to the user.
- 11 Dec (before deploy): the notice moved into `_announce_day_stop()`: sent once per day, wrapped so that it can never raise on the exit path (the position is already closed and saved when it runs); wording names LIVE_MAX_DAILY_LOSS when that is the smaller cap. `status()` also returns `day_stop_per_lot`. The S7-only amount (₹2,000, paper) cannot reach the broker: `LiveConfig` reads `settings.day_stop_loss_per_lot`. Tests in `tests/test_day_stop.py`.

## 2026-12-11: S8_ADAPTIVE becomes the live strategy, V2 paper only (user decision, 03:40 IST)
User: "today make s8 live with 10 lots 10k stop...make v2 paper only".
- Code (backend, uncommitted at writing): `S8_ADAPTIVE` added to `SUPPORTED_STRATEGIES`. All S8 exits go through `engine._close` / `_price_exit` (wall collapse, +4.9% target on a tick, premium / spot stop, T1 half and trailing for the normal fade, time exit, and the expiry-momentum ladder via `s7.evaluate_exit`). `broker._live_lots(trade)`: LIVE_LOTS, scaled down when the paper trade is deliberately smaller than the strategy's normal size, so an expiry-momentum trade (paper 5 of 10 lots) buys 5 live lots; never more than LIVE_LOTS. Tests: `tests/test_s8_adaptive.py` (live fade buys 650; momentum buys 325; V2 sends nothing when S8 is live; end to end: a quiet fade buys through the engine and its +4.9% target tick sells it on Dhan). 456 backend tests.
- Server `.env` to set WITH the deploy (not before: the old code raises at start-up when LIVE_STRATEGY_ID is not supported, which would stop the paper engine too): `LIVE_STRATEGY_ID=S8_ADAPTIVE`, `LIVE_LOTS=10`, `LIVE_MAX_LOTS=10`, `LIVE_MAX_DAILY_LOSS=10000` (= ₹1,000 × 10 lots). Paper S8 also runs 10 lots with a ₹10,000 day stop.
- What the user was told: S8 has never traded, even on paper; its +91.7k is a replay of 8 days it was designed on; half of that is two expiry mornings (next expiry Tue 15 Dec); the 2-minute rule is off; the live broker sells exits with its ladder (limit 1.5% below, then 5%, then market), it does not rest a real limit at the +4.9% target.
- **Done 11 Dec 03:49 IST:** deployed backend 36b6ef5 (456 server tests passed); server `.env` set to LIVE_STRATEGY_ID=S8_ADAPTIVE, LIVE_LOTS=10, LIVE_MAX_LOTS=10, LIVE_MAX_DAILY_LOSS=10000 (backup `data/backup/env-before-s8-live-2026-12-11`). Pre-flight on the server: all checks passed (token valid to 12 Dec 03:32, static IP whitelisted, funds ₹2,99,888, no open F&O positions). Context dry run on the server: 4 recorded days (7-10 Dec), yardstick 36.7 points for 11 Dec, confirmation rule off. Service starts at 09:05 on its schedule.


## 2026-12-14: S8 at 20 lots, day stop ₹20,000 (user's decision)

User, 14 Dec ~01:00 IST: "for today market i would like to go with 20 lots", then "yes set 20 lots, keep day stop 20000".
- Server .env: LIVE_LOTS=20, LIVE_MAX_LOTS=20, LIVE_MAX_DAILY_LOSS=20000 (was 10 / 10 / 10000; backup data/backup/env-before-20-lots-2026-12-14). TRADE_LOTS_OVERRIDE stays 10 (paper size). Restarted 01:01; live status shows 20 lots, cap 20,000, not halted; feed connected; token valid until 15 Dec 00:52.
- Funds ₹3,28,791: covers an option price up to about ₹245 at 1,300 qty; a dearer entry is skipped. Pre-flight's funds line says FAIL because it assumes ₹300 (₹3.9L); all other checks pass.
- The user said "for today". Not decided: whether 15 Dec goes back to 10. At 20 lots, S8's expiry-momentum trades on Tue 15 Dec (first time live) would be 10 lots.

### 14 Dec 10:54: day stop raised to ₹30,000 mid-session (user's decision)

- First S8 live trade: 25950 CE, 1300 qty, 96.30 (10:37) → 81.65 (10:44), gross −19,045 (wall collapse). Paper S8 was −10,135 net, so its paper day stop (₹10,000) had already stopped S8, and live only mirrors paper entries: live was stopped too, although live status said day_stop_hit=false.
- User: "INCREASE THE stop loss from 20000 to 30000". The cap is min(LIVE_MAX_DAILY_LOSS, per-lot stop × LIVE_LOTS), so both changed in the server .env: LIVE_MAX_DAILY_LOSS=30000, DAY_STOP_LOSS_PER_LOT=1500 (backup data/backup/env-before-30k-stop-2026-12-14). Restarted with no open position.
- Side effect: every paper strategy except S7 (stays ₹2,000/lot) now has ₹1,500/lot = ₹15,000 at 10 lots. V4 and S8, both stopped, can trade again.
- Open: whether this is for 14 Dec only or the new rule.

### 14 Dec ~23:00: back to 10 lots and ₹10,000 (user's decision)

User: "yes, set 10 lots and 10000 day stop". Server .env: LIVE_LOTS=10, LIVE_MAX_LOTS=10, LIVE_MAX_DAILY_LOSS=10000, DAY_STOP_LOSS_PER_LOT=1000 (all strategies back to ₹1,000/lot; S7 ₹2,000). Backup data/backup/env-before-10-lots-2026-12-14. 14 Dec live result: 3 trades, net −32,277. Expiry-momentum trades on 15 Dec are live at 5 lots. Dropping QUIET: proposed, undecided.

## 2026-12-15 11:48: live buy limit raised from 1% to 3% (user's decision)

First live expiry morning of S8 (5 lots): 3 paper trades (+12,420 net); live filled only the loser (25900 CE, 49.50 → 42.95, −2,129 gross). The 09:46 PE (limit 66.95, paper +13,016) and the 11:26 CE (limit 54.35, paper +1,374) were cancelled after 5 s: the price jumped past ask × 1.01 on the breakout. User: "raise the limit to 3% now".
- Server .env: LIVE_ENTRY_BUFFER_PCT=0.03 (new line; default 0.01; backup data/backup/env-before-3pct-buffer-2026-12-15). Restarted 11:48 with no live position open. It applies to every live buy, so also S8's normal trades from 16 Dec (all 8 of those filled at 1% on 11 and 14 Dec).
- Untested when set; the 15 Dec post-close study compares 1/2/3/5%. Decide then whether to keep it.
- **Reverted the same morning** (user: "no revert it..will decide at night"): LIVE_ENTRY_BUFFER_PCT line removed, back to the 1% default, server restarted with no live position open. The limit is to be decided on the evening of 15 Dec after the study.

## 2026-12-16: separate 5% buy limit for expiry-morning trades (user: "yes build the 5% limit for expiry-morning trades")

`LiveBroker._entry_buffer`: signal types with `_MOMO_` use `LIVE_MOMENTUM_ENTRY_BUFFER_PCT` (default 0.05, never below `LIVE_ENTRY_BUFFER_PCT`); every other live buy keeps 1%. The cash check uses the same limit. Paper fills unchanged. 596 tests pass. Evidence: session-2026-12-15-market.md. In the working tree, to be committed by the user and deployed; first use is the next expiry, 22 Dec.

## 2026-12-16 00:4x: S8 at 5 lots, day stop ₹5,000 (user's decision)

User asked which strategy is best for Wednesday; I recommended keeping S8 at half size (three live days: net −9,520; S17/S16 have no normal paper day yet and cannot send real orders). User: "yes, set 5 lots and 5000 day stop". Server .env: LIVE_LOTS=5, LIVE_MAX_LOTS=5, LIVE_MAX_DAILY_LOSS=5000 (was 10 / 10 / 10000; backup data/backup/env-before-5-lots-2026-12-16). Paper stays 10 lots. At 5 lots an expiry-morning trade is round(2.5) = 2 lots. Comparison on the 8 normal days: research/expiry_momentum_2026-12-15/results_live_choice.txt.

## Rule 9: USER MODE, the day's sell switch (built 17 Dec 2026, user-specified; DEPLOYED 17 Dec 11:54, commit dc05a3e, with S8 V2 on paper; Mac sounds installed 11:55)
User's words: buys are always the algo's; sells have ONE setting for the trading day, not per trade; while he watches he switches user mode on and decides, when away he switches it off and the algo takes over; alerts and sounds for live trades only, in both modes; everything in one section of the Live page. Decisions by question: switch ON with a trade open → keep it, the user decides; switch OFF with a trade held → the user still handles that one IF the strategy has already signalled its sell; before that signal (or after only the first-target signal) the algo takes it back and sells on its next signal, with its own stops instead of the safety sell (changed 17 Dec 12:30 on the user's yes; committed 283811b, deployed 17 Dec 16:06, loaded from 18 Dec 09:05); emergency sell at ₹1,000 per lot loss; every day starts with the algo; sell alarm 3 times within a minute; buy sound for real live buys only.
- `broker.user_mode`, `sounds_on`, `alerts` (day's list, max 200) in state-DATE.json. `LivePosition.user_sells / waiting_for_user / algo_selling / signal_* / safety_fired / last_price / high / low`.
- `_sell`: user's trade + a strategy signal → `_ask_user` (or `_ask_half` for the first target, `_hand_over` when his own Dhan order waits): no order, alert with buttons, event `sound sell`. `FORCED_SELLS` always sell: user_sell, user_safety, live_squareoff, telegram_sell, manual_flatten. A sale the algo started is finished (`algo_selling`).
- Safety sell: `on_price` (every live tick; a second price ≥ 0.4 s later must confirm) and the 30 s chain (last price and bid). Setting `LIVE_USER_SAFETY_LOSS_PER_LOT` (1000; 0 = off). Blocked by his own waiting Dhan order → urgent alarm.
- Square-off also works when the Dhan order book cannot be read (it did not before, in manual mode without an order).
- API: POST /live/user-mode?on=, /live/sounds?on=, /live/positions/{id}/sell, /hold. Telegram: /user /algo /mode /hold, buttons "Sell now" / "Hold" tied to one trade id.
- Mac sounds: `scripts/mac_alerts.py` follows the event log over ssh (events `sound`, `sound_stop`, `sounds`): Hero = buy, Sosumi ×3 = your decision, Glass = sold. `scripts/remote.sh alerts-install | alerts-remove | alerts-test | alerts-status` (launchd com.dhanalgo.alerts, log ~/Library/Logs/dhanalgo-alerts.log).
- Frontend: `components/live/LiveTradePanel.tsx`, `SellDecisionBar.tsx` (red bar on the other pages). Hidden with an older backend.
- Tests: test_live_user_mode.py (43, incl. 120 random-failure days: never short, flat by 15:10), test_live_controls.py, test_mac_alerts.py, Telegram buttons; 696 in all, 16 of 16 deliberate breaks caught. Rehearsed in the browser against FakeDhan with the real ticks of 17 Dec 10:30.
- To know: a safety sell at 1,000 per lot also reaches the live day stop (same amount): no new live buy that day. While the user holds a trade no new live buy is made; S8 gives one sell signal per trade, after that only the 5% fall warnings, the safety sell and 15:10.

## Rule 10: LIMIT SELL from the Live page (user-specified 17 Dec 2026)
State: all of it committed (backend ae0eb73, frontend a07ead8) and deployed 17 Dec 16:06; first loaded by the 09:05 start on Fri 18 Dec.
User's words: one button that places a sell order 1 point above whatever the buy price (59.05 → 60.05) and keeps it; a box to type any price; "if any existing limit open exists then modify that order, if not create it"; a way to cancel it.
- One SELL LIMIT for everything held, in either mode. Price = real average buy + 1.00, or the typed price, rounded up to 0.05. +1 is one click without a question; a typed price at or under the market asks first, because it sells at once (it is not a stop loss).
- Already an order waiting: it is changed at Dhan (PUT /orders/{id}). That includes an order the user placed in the Dhan app: the algo takes it over, and from then on it no longer blocks anything. Partly sold, or several app orders: cancelled and one new order for the rest (Dhan's docs do not say what "quantity" means on a partly sold order). A stop-loss order in the app is not replaced, only cancelled on the button.
- Cancel button: cancels the page's order or the one from the Dhan app; sells nothing. If the price is under the safety price by then, the safety sell acts.
- It is the algo's own order: S8's exit in algo mode, Sell now, safety sell, 15:10, Sell everything, /sell cancel it first and sell what is left (about 1 second more). A signal in USER mode only asks; the order stays. The first-target half sale is skipped while it waits.
- Fills noticed on the live tick, else every 30 s. Survives a restart. The page shows the user's Dhan-app orders within 30 s, before any signal.
- An untouched Dhan-app order no longer blocks the safety sell and Sell now: see the exception under rule 8.
- Code: `broker.py` rule 10, `dhan_orders.modify_order`, `router.py` `/live/positions/{id}/limit[?price=]` and `/limit/cancel`, page `LimitSell` in `LiveTradePanel.tsx`; tests `tests/test_live_limit_sell.py`. Changing or cancelling a Dhan-app order through the API follows Dhan's docs but has not been tried on the real account.
- Net of +1 point at 5 lots: about ₹232 on a ₹59 option, ₹142 on a ₹176 option.

### 17 Dec 12:55, 25650 CE: why −10,325 and not about −5,000
Bought 325 @ 173.60 in USER mode. The user had placed SELL 325 @ 174.00 in the Dhan app. 12:58:30 safety price 158.20 reached: the safety sell was BLOCKED by that order (rule 8; alarm, Telegram). 13:00:27 S8 signalled a sell at 160.35. 13:04:41 and 13:04:44 the user pressed Sell now: also blocked, and the page said nothing (fault, fixed above). Sold by hand at 141.83. Day −12,525.50 gross; day stop reached 13:05, no new live trades that day.

## Rule 11: the user decides the BUYS too (built 18 Dec 2026, user-specified; backend 52de04b, frontend 05f0edf; DEPLOYED 18 Dec 02:14, first run 18 Dec 09:05)
User's words: "instead of algo taking trades by itself, make it user mode by default as always"; every buy signal of whichever strategy is live comes to the dashboard with chart, alarm and buttons and waits for the user; more than 10 minutes, then it cancels automatically.
- Two switches, Buys and Sells, each You / Algo. BOTH start on You every morning (this replaces "every day starts with the algo" in rule 9). A restart keeps them. `LIVE_USER_MODE_DEFAULT`, `LIVE_SIGNAL_MINUTES`.
- Works for whichever strategy `LIVE_STRATEGY_ID` names (it must be in `SUPPORTED_STRATEGIES`). Paper strategies never appear.
- Signal: nothing ordered. Buy now = limit 1% above the price at the press (5% for expiry-morning trades), cancelled if not filled in 5 s, signal stays open. Typed price = ONE limit buy waiting at Dhan; another price changes it. Cancel order keeps the signal. Skip ends it.
- Ends after 10 minutes, or earlier when the strategy closes its paper trade (user's choice by question); a waiting order is then cancelled. A fill during the cancel = the user owns the trade.
- All entry rules are checked again at the press. Halt, HALT file, day stop and 15:10 also cancel a waiting buy order. Typed price more than 10% above the market is refused. Part filled: the rest is cancelled after 10 s.
- Telegram: Buy now / Skip buttons tied to one signal; /user and /algo set both switches. Sound "signal" (alarm clock beeps every 4 s, up to 1 minute).
- A signal is a separate record (`LiveSignal`), not a position, so no sell rule can act on it. Not bought = a NOT_ENTERED row with the reason.
- Code: `broker.py` rule 11, `router.py` `/live/signals/{id}/buy[?price=]|cancel-order|skip` and `/live/user-buys`, page `BuySignalCard.tsx`, `OptionChart.tsx`; tests `tests/test_live_buy_signal.py` (4,000 extra random failure runs passed). Not yet seen on the real account: changing or cancelling a waiting BUY order.
- S8's last 20 trades (11-17 Dec): median hold 5.6 min (0.5 to 14.3); price 60 s after the signal: mean -0.2%, single trades up to 11%.

## 2026-12-29: S7_EXPIRY_SCALP becomes the live strategy, S8 paper only (user decision, 02:38 IST)
User's words: "Tomorrow i want to make s7 as live trading strategy with 5 lots ... only s7 should trade live with 5 lots and make Algo as default for tomorrow.. no user intervention. s8 not required: so make it paper only." Written at 02:38 on 29 Dec, an expiry day; taken as the 29 Dec session (S7 trades on expiry days only; next: 5 Jan 2027).
- Code (backend 143903f, deployed 29 Dec 02:47, restarted 02:48; server tests 1441 passed): `S7_EXPIRY_SCALP` added to `SUPPORTED_STRATEGIES`. S7's own rules are unchanged. `_entry_buffer`: signals `S7_BREAK_*` get the 5% momentum buy limit that `S8_MOMO_*` has (same kind of trade; told to the user, who can ask for 1%). S8 stays in `SUPPORTED_STRATEGIES`, as V2 did.
- Server .env: `LIVE_STRATEGY_ID=S7_EXPIRY_SCALP` (backup `data/backup/env-before-s7-live-2026-12-29`). Unchanged: LIVE_LOTS=5, LIVE_MAX_LOTS=5, LIVE_MAX_DAILY_LOSS=5000, DAY_STOP_LOSS_PER_LOT=1000, paper 10 lots.
- Live day stop: first left at ₹5,000; at about 02:50 the user chose ₹10,000 ("proceed for live also 10000"). Built as: S7 as the live strategy uses its own ₹2,000 per lot (`LiveConfig.from_settings`, backend d5d91ce + test fix 72ade8f, deployed 03:00, restarted 03:00); every other live strategy keeps ₹1,000 per lot. Server .env LIVE_MAX_DAILY_LOSS=10000 (backup `data/backup/env-before-s7-day-stop-10000-2026-12-29`); DAY_STOP_LOSS_PER_LOT stays 1000, so paper strategies are unchanged. `/live/status` after the restart: cap 10,000, 2,000 per lot, both switches still Algo. If S8 or V2 goes live again, set LIVE_MAX_DAILY_LOSS back to 5000 (their cap is 1,000 × lots anyway).
- Lesson: `tests/test_day_stop.py::test_live_config_reads_the_same_setting` read the machine's own LIVE_STRATEGY_ID and failed on the server only; it now names its strategy. Run the suite with `LIVE_STRATEGY_ID=S7_EXPIRY_SCALP` locally when a change depends on the live strategy.
- Algo for the day: both switches set to Algo through the API (`/live/user-buys?on=false`, `/live/user-mode?on=false`) at 02:49, saved in `state-2026-12-29.json`, so a restart keeps them. `LIVE_USER_MODE_DEFAULT` was NOT changed: from 30 Dec both switches start on You again (rule 11).
- Checks: preflight all PASS (token to 30 Dec 02:32, IP whitelisted, funds ₹2,76,169, no open positions); `/live/status`: S7_EXPIRY_SCALP, 5 lots, cap 5,000, user_mode false, user_buys false.
- Tests: `tests/test_s7_expiry_scalp.py` now proves a breakout from the engine buys 5 lots and the stop sells them at the simulated Dhan with nobody pressing anything; S8 sends nothing while S7 is live.
- Evidence told to the user again: S7 lost on all 50 expiry days of 2026 taken together (-2.98 lakh at 10 lots, `s7-expiry-days-2026.md`); 15 and 22 Dec were good days. S7's exits are judged every 30 seconds, so a real stop can sell below 20%.
- Frontend af9998a: S7's exit text no longer says "Paper only".
- Not decided: what is live from 30 Dec (S7 does nothing on non-expiry days). Ask.


## 2026-12-30: a second sale by hand of a contract got the average price (fixed, backend dd4f766)
- Found when the user asked for the 29 Dec result: the day report said LIVE net −1,931, Dhan's ledger says **+1,474.41** (gross +2,008.50, charges 534.09). 7 trades of S7 at 5 lots; the user sold 5 of them from the Dhan app.
- Cause: `_absorb_outside_sells` priced a hand sale as Dhan's day sell value of the contract minus the algo's own sells only. Earlier `OUTSIDE` sells of the same contract were left in, so the second hand sale got the average of both: 25300 PE 11:17 saved at 38.50 (Dhan 44.00), 25250 PE 12:07 saved at 33.00 (Dhan 38.00). The live day stop counts the same figure (`realized_today`), so it could have stopped too early.
- Fix: every sale already booked is taken off, by hand or by the algo. Three tests in `tests/test_live_broker.py` (two trades of one contract both sold by hand; two part sales of one trade; a hand sale after the algo's own sale). Deployed 30 Dec 01:27, restarted 01:27; server tests 1444 passed. Not pushed to GitHub at writing.
- 29 Dec record corrected on the server from Dhan's trade book: `data/live/state-2026-12-29.json` (two `avg_price` and two `sold_value` fields) and the live section of `data/reports/report-2026-12-29.md` (with a correction line). Originals: `data/backup/state-2026-12-29-before-sell-price-fix.json`, `data/backup/report-2026-12-29-before-sell-price-fix.md`. The events log and the Telegram messages of the day still carry the old figures.
- Earlier days with a hand sale (9, 10, 11, 15, 16, 17 Dec) were compared with Dhan's trade history per contract: all agree.
- How to check a live day against Dhan (read-only): `GET /v2/ledger?from-date=&to-date=` gives the day's net after charges; `GET /v2/trades` is the trade book of the last session (until the next one starts); `GET /v2/trades/{from}/{to}/{page}` is the history, one row per order, and it has a day only from the next day.
- 29 Dec by hand against the algo's own exits (paper S7, same trades): roughly ₹2,400 worse over the five hand sales; the last one cost most (a SELL @ 40 waiting in Dhan kept the algo from selling at about 29; it went at 22.60).

## 2026-12-30: A4_OPPOSITE_V6 becomes the live strategy, S7 back to paper (user decision, 01:31 IST)
User's words: "make A4V6 strategy live today with 5 lots" (asked after hearing that S7 trades expiry days only; next 5 Jan 2027).
- Code (backend 64d8115, deployed 30 Dec 01:39, restarted 01:40; server tests 1449 passed): `A4_OPPOSITE_V6` added to `SUPPORTED_STRATEGIES`. Its rules are unchanged: first touch of yesterday's high or low, wall at the level → bounce, no wall → break, bought after a confirming 1-minute close within 15 minutes, sold 60 minutes after the buy or at 15:15 (live square-off 15:10). One trade per level per day. The other A strategies stay out of `SUPPORTED_STRATEGIES`.
- Server .env: `LIVE_STRATEGY_ID=A4_OPPOSITE_V6`, `LIVE_MAX_DAILY_LOSS=5000` (was 10000 for S7); backup `data/backup/env-before-a4v6-live-2026-12-30`. Unchanged: LIVE_LOTS=5, LIVE_MAX_LOTS=5, DAY_STOP_LOSS_PER_LOT=1000, paper 10 lots. The user named no stop: the ₹1,000 per lot rule gives ₹5,000.
- Switches: both left on You (the default): a buy signal waits 10 minutes for the user's press; the user decides the sell, with the safety sell at ₹1,000 per lot.
- Told to the user: A4 V6 has **no stop-loss of its own**; with the switches on Algo nothing sells it before 60 minutes. Evidence: not proven (`pdh-pdl-recorded-days-2026-12-22.md`, `level-variants-2026-12-26.md`); on 29 Dec the paper trade made +7,117 at 10 lots, one trade.
- Only one live position at a time: if both levels trade within 60 minutes of each other, the second buy is skipped live (paper takes both).
- Levels for 30 Dec: high 25,428.85, low 25,141.90 of 29 Dec, from our own ticks (375 candles); Dhan's candles of 29 Dec were not out at 01:35.
- Checks: preflight all PASS (token to 31 Dec 01:17, IP whitelisted, funds ₹2,77,705, no open positions); `/live/status`: A4_OPPOSITE_V6, 5 lots, cap 5,000.
- Tests (`tests/test_a4_versions.py`): the engine's entry buys 5 lots at the simulated Dhan, 80 points against it nothing sells, the 60-minute exit sells; in user mode it only asks; A4 and V2 send nothing while V6 is live. Run the suite with `LIVE_STRATEGY_ID=A4_OPPOSITE_V6` too.
- Not decided: whether it stays live after 30 Dec, and what is live on the 5 Jan expiry. Ask.
- 30 Dec ~01:45, the user: both switches on Algo for today. Set through the API (`/live/user-buys?on=false`, `/live/user-mode?on=false`), saved in `state-2026-12-30.json`; `LIVE_USER_MODE_DEFAULT` untouched, so 31 Dec starts on You. With Algo there is no safety sell: nothing sells A4 V6 before its 60 minutes.

## 2026-12-30 (evening): two live strategies at once, built and tested, NOT deployed yet
User's words: "for tomorrow ... A4V6 5 lots with algo ... along with that the P3 strategy as well ... both should be individual and both should not clash ... one strategy bought the same option, another strategy also buys the same option. Then while doing a sell, what happens? ... Check it, analyze it, and test it."
- Finding: as deployed (64d8115) it was NOT possible. `handles()` knew one `LIVE_STRATEGY_ID`, and `_entry_block` refused any buy while another live position was open. What already fitted: every live trade has its own record and Dhan order ids, a sell only sells that trade's `held`, and the checks against Dhan (rule 7, reconcile) already add up all trades of a contract.
- Built (backend and website working trees, not committed at writing):
  - `LIVE_STRATEGY_ID` takes several ids separated by commas (`LiveConfig.strategy_ids`). One broker, one ledger, one order queue.
  - Per strategy: one open trade at a time, the count of buys (`LIVE_MAX_ENTRIES_PER_DAY`), and the day stop (`loss_cap_for`: ₹1,000 per lot x LIVE_LOTS, S7 ₹2,000, `LIVE_MAX_DAILY_LOSS` is the ceiling of each). One strategy stopping does not stop the other. `LIVE_LOTS` is the same for all.
  - `P3_SKEW_TREND` added to `SUPPORTED_STRATEGIES` (rules unchanged, base locked: bought at 12:00, sold after 120 minutes or 15:10, no stop). P1 and P2 sell options: never in the broker.
  - Same option held by both: Dhan shows one position with the sum, the ledger two trades; each exit sells its own quantity. A sale by hand in the Dhan app is booked to the oldest open trade of that contract first. A halt stops new buys of both; exits keep working.
  - Alerts, sounds and Telegram lines say whose trade it is ("[A4 V6] ...") when more than one strategy is live; `/live/status` has `strategies`, `by_strategy`, `day_stops_hit`; `/status` in Telegram, the pre-flight, the day report and past days name each strategy. With one live strategy every text is as before.
  - Website: the Live page shows "A4 V6 + P3", each one's P&L and day stop, a badge on every open trade and table row, and the paper trades of both.
- Tests: `tests/test_live_two_strategies.py` (29): different options; the same option (either exits first, both at once, square-off, orphan, sold by hand in part and in full, Dhan lagging, a waiting limit sell of one beside the other's exit); 60 random-failure runs never short; day stop and buy count per strategy; halt; restart; status, Telegram, report; user mode; and through the real engine A4 V6 (11:30) and P3 (12:00) buy the same call, A4 V6's 325 are sold at 12:30, P3's at 14:00. Whole suite 1,480 passed, also with the server's planned settings in the environment.
- Recorded days through the real engine with both live on the simulated Dhan (scratch script, not kept): 29 Dec 4 orders, 30 Dec 6 orders with two trades open at once (P3 12:00-14:00, A4 V6 13:07-14:07); never short, no halt, ledger equal to Dhan on every tick; the replayed paper trades equal the server's reports of those days.
- Limits told to the user: tested on the simulated Dhan only, the first real two-strategy day would be 31 Dec; neither strategy has a stop-loss, so with Algo a trade can lose far more than the day stop, which only stops new buys; two day stops of 5,000; an order placed by hand in the Dhan app on an option both hold makes both trades stand aside (rule 8 reads the contract, not the trade): use the Live page's buttons.
- Server at 21:26: A4_OPPOSITE_V6 live, 5 lots, cap 5,000; pre-flight all PASS, funds ₹2,92,529 (two 5-lot trades at ₹300 need about ₹1,95,000); token ends 31 Dec 01:17.
- To go live on 31 Dec (waits for the user's yes): commit both repos, deploy, `.env` `LIVE_STRATEGY_ID=A4_OPPOSITE_V6,P3_SKEW_TREND` (with a backup), restart, pre-flight; both switches to Algo can only be saved after midnight (the day's state file).

## 2026-12-31 (00:27 IST): A4 V6 + P3 both live, deployed (user: "yes, commit and deploy, set both switches to Algo")
- Commits: backend d9deecc, website fa9b085 (not pushed to GitHub at writing). Deployed 00:30, server tests 1,479 passed, restarted 00:30.
- Server .env: `LIVE_STRATEGY_ID=A4_OPPOSITE_V6,P3_SKEW_TREND`; backup `data/backup/env-before-two-live-2026-12-31`. Unchanged: LIVE_LOTS=5, LIVE_MAX_LOTS=5, LIVE_MAX_DAILY_LOSS=5000, DAY_STOP_LOSS_PER_LOT=1000.
- Both switches on Algo for 31 Dec through the API, saved in `state-2026-12-31.json`; `LIVE_USER_MODE_DEFAULT` untouched, so the next day starts on You.
- Checks: pre-flight all PASS (token to 1 Jan 00:29, IP whitelisted, funds ₹2,91,941, no open positions); `/live/status`: both strategies, 5 lots, cap 5,000 each, user_buys false, user_mode false.
- The user asked whether any strategy logic changed: no. In `strategies/` only P3's texts changed; the engine is untouched.
- Not decided: whether both stay live after 31 Dec, and what is live on the 5 Jan expiry. Ask.

## 2026-12-31 (00:55 IST): a sale by hand of an option two trades hold: the user says whose it was
User's words: "I will sell in the Dhan app if something goes wrong ... in the website show me the manual sells ... there I will select which strategy I sold ... without affecting main core logic: implement this", then "yes, commit and deploy and restart".
- Backend fb3687f, website 198f758 (not pushed to GitHub at writing). Deployed 00:54, server tests 1,487 passed, restarted 00:55; pre-flight all PASS; status: both strategies, Algo for both switches kept, nothing held.
- A hand sale is still booked at once to the oldest open trade of the contract (that is what keeps the algo from selling it twice). New: `/live/status` has `hand_sales` (each with `move_to`: the other OPEN trades of the same option that hold at least that quantity); an alert "Sold by hand: whose trade was it?" comes once; `POST /live/positions/{id}/hand-sale/{order}/move?to={id}` (`LiveBroker.move_hand_sale`) moves the booked OUTSIDE sale to the other trade. The first trade holds its quantity again (reopened if the sale had closed it; its strategy decides the sell; if its paper trade is already gone the next housekeeping sells it as `orphan_exit`); the other trade closes as `sold_outside` when nothing is left. Ledger only: no order to Dhan, the sum held is unchanged. It can be moved back.
- Refused, nothing changed: the other trade holds less than was sold; an order of either trade is still waiting at Dhan.
- The only edit in the old booking code: the tag of an OUTSIDE sale is now one above the highest the trade has (the same number as before unless a sale was moved away).
- Website: an amber card on the Live page, only while there is another trade it could have been.
- Tests: 8 more in `tests/test_live_two_strategies.py` (37 in all). Simulated Dhan only.
