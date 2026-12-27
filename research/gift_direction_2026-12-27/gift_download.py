"""
Download Dhan's own 1-minute GIFT Nifty candles (security 5024, IDX_I), every hour it trades, one gzip CSV per year:
data/index/giftnifty-1m-YEAR.csv.gz with ts = chart clock (IST written as UTC), like the other index files.
Runs on the server from the backend folder: PYTHONPATH=. .venv/bin/python /tmp/gift_download.py 2024 2026
Read-only, about 13 requests a year, never 08:45-15:40 IST on a weekday (shares the live rate limit).
"""
import csv, gzip, sys, time, datetime as d
from pathlib import Path
import httpx
from app.config.settings import settings as s
OUT = Path("data/index"); OUT.mkdir(parents=True, exist_ok=True)
IST = d.timezone(d.timedelta(hours=5.5)); SHIFT = 19800
cl = httpx.Client(headers={"access-token": s.dhan_access_token, "client-id": s.dhan_client_id, "Content-Type": "application/json"}, timeout=120)
now = d.datetime.now(IST)
if now.weekday() < 5 and (8, 45) <= (now.hour, now.minute) <= (15, 40): sys.exit("market hours: not downloading")
for year in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    rows, first, last = {}, d.date(year, 1, 1), min(d.date(year, 12, 31), now.date() - d.timedelta(days=1))
    while first <= last:
        until = min(first + d.timedelta(days=27), last)
        for attempt in range(5):
            r = cl.post("https://api.dhan.co/v2/charts/intraday", json={"securityId": "5024", "exchangeSegment": "IDX_I", "instrument": "INDEX", "interval": "1",
                                                                        "oi": False, "fromDate": f"{first} 00:00:00", "toDate": f"{until} 23:59:59"})
            if r.status_code in (401, 403): sys.exit(f"token refused ({r.status_code})")
            if r.status_code == 200 or r.status_code == 400: break
            time.sleep(10 * (attempt + 1))
        v = r.json() if r.status_code == 200 else {}
        for i, ts in enumerate(v.get("timestamp", [])):
            rows[(int(ts) + SHIFT) // 60 * 60] = (v["open"][i], v["high"][i], v["low"][i], v["close"][i])
        print(first, until, r.status_code, len(v.get("timestamp", [])), flush=True)
        first = until + d.timedelta(days=1); time.sleep(1.0)
    with gzip.open(OUT / f"giftnifty-1m-{year}.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh); w.writerow(["ts", "open", "high", "low", "close"]); w.writerows((t, *x) for t, x in sorted(rows.items()))
    print("giftnifty", year, len(rows), "candles,", len({t // 86400 for t in rows}), "days", flush=True)
