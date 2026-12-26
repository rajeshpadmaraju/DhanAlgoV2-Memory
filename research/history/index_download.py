"""
Download Dhan's own 1-minute candles of other indices (Sensex, Bank Nifty, India VIX), one gzip CSV per index and year,
in the same shape as the NIFTY history (ts = chart clock, IST written as UTC; session 09:15-15:29).
Runs on the server from the backend folder: PYTHONPATH=. .venv/bin/python data/history/index_download.py 2022 2026
Read-only, a few requests per index and year, never 08:45-15:40 IST on a weekday (shares the live rate limit).
"""
import csv, gzip, sys, time, datetime as d
from pathlib import Path
import httpx
from app.config.settings import settings as s
INDEX = {"sensex": "51", "banknifty": "25", "vix": "21"}
OUT = Path("data/index"); OUT.mkdir(parents=True, exist_ok=True)
IST = d.timezone(d.timedelta(hours=5.5)); SHIFT, DAY, OPEN, CLOSE = 19800, 86400, 555 * 60, 930 * 60
cl = httpx.Client(headers={"access-token": s.dhan_access_token, "client-id": s.dhan_client_id, "Content-Type": "application/json"}, timeout=60)
now = d.datetime.now(IST)
if now.weekday() < 5 and (8, 45) <= (now.hour, now.minute) <= (15, 40): sys.exit("market hours: not downloading")
for name, sid in INDEX.items():
    for year in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        rows, first, last = {}, d.date(year, 1, 1), min(d.date(year, 12, 31), now.date() - d.timedelta(days=1))
        while first <= last:
            until = min(first + d.timedelta(days=80), last)
            for attempt in range(5):
                r = cl.post("https://api.dhan.co/v2/charts/intraday", json={"securityId": sid, "exchangeSegment": "IDX_I", "instrument": "INDEX", "interval": "1",
                                                                            "oi": False, "fromDate": f"{first} 09:00:00", "toDate": f"{until} 15:31:00"})
                if r.status_code in (401, 403): sys.exit(f"token refused ({r.status_code})")
                if r.status_code == 200 or r.status_code == 400: break
                time.sleep(10 * (attempt + 1))
            v = r.json() if r.status_code == 200 else {}
            for i, ts in enumerate(v.get("timestamp", [])):
                at = int(ts) + SHIFT
                if OPEN <= at % DAY < CLOSE: rows[at // 60 * 60] = (v["open"][i], v["high"][i], v["low"][i], v["close"][i])
            first = until + d.timedelta(days=1); time.sleep(1.0)
        with gzip.open(OUT / f"{name}-1m-{year}.csv.gz", "wt", newline="") as fh:
            w = csv.writer(fh); w.writerow(["ts", "open", "high", "low", "close"]); w.writerows((t, *x) for t, x in sorted(rows.items()))
        print(name, year, len(rows), "candles,", len({t // DAY for t in rows}), "days", flush=True)
