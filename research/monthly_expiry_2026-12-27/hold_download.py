"""Runs on the server from the backend folder: PYTHONPATH=. .venv/bin/python data/history/monthly_hold/hold_download.py
Reads hold_jobs.json, asks Dhan's rollingoption for each [day, expiryCode, type, offset] of the MONTHLY contract (1 minute), appends one line per
call to hold_rows.jsonl (only 09:15-10:00 and 15:00-15:29). Read-only, resumable, one call at a time, never 08:45-15:40 IST on a weekday."""
import json, sys, time, datetime as d
from pathlib import Path
import httpx
from app.config.settings import settings as s
HERE = Path(__file__).parent; OUT = HERE / "hold_rows.jsonl"; IST = d.timezone(d.timedelta(hours=5.5))
F = ["open", "high", "low", "close", "volume", "oi", "strike", "spot"]
cl = httpx.Client(headers={"access-token": s.dhan_access_token, "client-id": s.dhan_client_id, "Content-Type": "application/json"}, timeout=40)
calls = [tuple(c) for c in json.load(open(HERE / "hold_jobs.json"))["calls"]]
done = {tuple(json.loads(l)["call"]) for l in open(OUT)} if OUT.exists() else set()
todo = [c for c in calls if c not in done]; pause, limited, empty, t0 = .3, 0, 0, time.time()
print(len(todo), "calls to do", flush=True)
with open(OUT, "a") as fh:
    for i, c in enumerate(todo):
        day, code, ot, k = c
        body = dict(exchangeSegment="NSE_FNO", interval="1", securityId=13, instrument="OPTIDX", expiryFlag="MONTH", expiryCode=code, strike="ATM" if k == 0 else f"ATM{k:+d}",
                    drvOptionType=ot, requiredData=F, fromDate=day, toDate=day)
        for attempt in range(12):
            now = d.datetime.now(IST)
            if now.weekday() < 5 and (8, 45) <= (now.hour, now.minute) <= (15, 40): sys.exit("market hours: stopping")
            try: r = cl.post("https://api.dhan.co/v2/charts/rollingoption", json=body)
            except httpx.HTTPError as e: print("net", type(e).__name__, flush=True); time.sleep(5); continue
            if r.status_code in (401, 403): sys.exit(f"token refused {r.status_code}")
            if r.status_code == 429 or r.status_code >= 500:
                limited += 1; pause = min(1.2, pause + .1); time.sleep(1.5 + attempt); continue
            break
        else: print("gave up on", c, flush=True); continue
        pause = max(.25, pause - .01); time.sleep(pause)
        v = (r.json().get("data") or {}).get("ce" if ot == "CALL" else "pe") or {} if r.status_code == 200 else {}
        rows = []
        for j, ts in enumerate(v.get("timestamp") or []):
            m = (int(ts) + 19800) % 86400 // 60 - 555
            if 0 <= m <= 45 or 345 <= m < 375: rows.append([m] + [v[f][j] for f in F])
        empty += not rows
        if r.status_code != 200: print("http", r.status_code, c, r.text[:100], flush=True)
        fh.write(json.dumps(dict(call=c, rows=rows)) + "\n"); fh.flush()
        if i % 100 == 99: print(f"{i + 1} done, {limited} limited, {empty} empty, pause {pause:.2f}, {time.time() - t0:.0f}s", flush=True)
print(f"FINISHED {len(todo)} calls, {limited} limited, {empty} empty, {time.time() - t0:.0f}s", flush=True)
