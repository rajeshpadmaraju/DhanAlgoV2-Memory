"""
Download NIFTY nearest-expiry option history (1 minute, ATM-10..ATM+10, CE+PE) from Dhan, one gzip CSV per day.
Runs on the server from the backend folder: PYTHONPATH=. .venv/bin/python data/history/download.py 2025-01-01 2026-12-15
Read-only. Newest day first, resumable (a finished day is skipped), never runs 08:45-15:40 IST on a weekday (shares the live rate limit).
OI of a row is the value at the END of its minute.
"""
import csv, gzip, sys, time, datetime as d
from pathlib import Path
import httpx
from app.config.settings import settings as s
OUT = Path("data/history/nifty_1m"); OUT.mkdir(parents=True, exist_ok=True)
H = {"access-token": s.dhan_access_token, "client-id": s.dhan_client_id, "Content-Type": "application/json"}
F = ["open", "high", "low", "close", "volume", "oi", "iv", "strike", "spot"]; IST = d.timezone(d.timedelta(hours=5.5))
cl = httpx.Client(headers=H, timeout=40)
def log(*a): print(d.datetime.now(IST).strftime("%H:%M:%S"), *a, flush=True)
def call(day, flag, ot, k):
    b = dict(exchangeSegment="NSE_FNO", interval="1", securityId=13, instrument="OPTIDX", expiryFlag=flag, expiryCode=1, strike="ATM" if k == 0 else f"ATM{k:+d}",
             drvOptionType=ot, requiredData=F, fromDate=day, toDate=day)
    for i in range(7):
        n = d.datetime.now(IST)
        if n.weekday() < 5 and (8, 45) <= (n.hour, n.minute) <= (15, 40): log("market hours: stopping"); sys.exit(3)
        try: r = cl.post("https://api.dhan.co/v2/charts/rollingoption", json=b)
        except httpx.HTTPError as e: log("net", type(e).__name__); time.sleep(15 * (i + 1)); continue
        time.sleep(.2)
        if r.status_code == 200: return (r.json().get("data") or {}).get("ce" if ot == "CALL" else "pe") or {}
        if r.status_code in (401, 403): log("token refused", r.status_code); sys.exit(2)
        if r.status_code == 429 or r.status_code >= 500: log("http", r.status_code, day, ot, k, "try", i + 1); time.sleep(15 * (i + 1)); continue
        return {}
    raise RuntimeError(f"gave up on {day} {ot} {k}")
a, b_ = (d.date.fromisoformat(x) for x in sys.argv[1:3]); day = b_; done = empty = 0
while day >= a:
    ds = day.isoformat(); f = OUT / f"{ds}.csv.gz"
    if day.weekday() < 5 or day == d.date(2025, 2, 1) or day == d.date(2026, 2, 1):      # Budget weekends traded
        if f.exists() or (OUT / f"{ds}.empty").exists(): day -= d.timedelta(days=1); continue
        try:
         if True and not (OUT / f"{ds}.empty").exists():
            flag = "WEEK"; first = call(ds, "WEEK", "CALL", 0)
            if not first.get("timestamp"): flag = "MONTH"; first = call(ds, "MONTH", "CALL", 0)
            if not first.get("timestamp"): (OUT / f"{ds}.empty").touch(); empty += 1
            else:
                rows = []; miss = 0
                for ot in ("CALL", "PUT"):
                    for k in range(-10, 11):
                        v = first if (ot, k) == ("CALL", 0) else call(ds, flag, ot, k)
                        if not v.get("timestamp"): miss += 1; continue
                        rows += [(t, "CE" if ot == "CALL" else "PE", k) + x for t, *x in zip(v["timestamp"], *(v[c] for c in F)) for x in [tuple(x)]]
                tmp = f.with_suffix(".tmp")
                with gzip.open(tmp, "wt", newline="") as fh: w = csv.writer(fh); w.writerow(["ts", "type", "offset"] + F); w.writerows(sorted(rows))
                tmp.rename(f); done += 1
                if done % 10 == 1 or miss: log(ds, flag, len(rows), "rows, missing series", miss, "| days", done, "empty", empty)
        except RuntimeError as e: log("SKIPPED for now:", e); time.sleep(60)
    day -= d.timedelta(days=1)
log("FINISHED days", done, "empty", empty)
