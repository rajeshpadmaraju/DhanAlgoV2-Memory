"""Download Binance daily candles, verify checksums, write one CSV per coin.
usage: python -I download.py RAW_DIR OUT_DIR"""
import csv, hashlib, io, sys, time, urllib.request, zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

BASE = "https://data.binance.vision/data/spot"
FIRST, LAST = date(2017, 8, 17), date(2026, 12, 26)


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except Exception:
            if attempt == 3:
                raise
            time.sleep(1 + attempt)


def names(sym):
    y, m = FIRST.year, FIRST.month
    while (y, m) < (LAST.year, LAST.month):
        yield f"monthly/klines/{sym}/1d/{sym}-1d-{y}-{m:02d}.zip"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    d = LAST.replace(day=1)
    while d <= LAST:
        yield f"daily/klines/{sym}/1d/{sym}-1d-{d}.zip"
        d += timedelta(days=1)


def main(raw, out):
    for sym in ("BTCUSDT", "ETHUSDT"):
        rows, files = {}, 0
        (raw / sym).mkdir(parents=True, exist_ok=True)
        for n in names(sym):
            f = raw / sym / n.rsplit("/", 1)[1]
            if not f.exists():
                blob = get(f"{BASE}/{n}")
                want = get(f"{BASE}/{n}.CHECKSUM").decode().split()[0]
                if hashlib.sha256(blob).hexdigest() != want:
                    raise SystemExit(f"bad checksum {n}")
                f.write_bytes(blob)
            files += 1
            z = zipfile.ZipFile(f)
            for r in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
                if not r[0].isdigit():
                    continue
                ms = int(r[0])
                if ms > 10**14:  # microseconds from 2025 on
                    ms //= 1000
                d = datetime.fromtimestamp(ms / 1000, timezone.utc).date()
                o, h, l, c = map(float, r[1:5])
                assert l <= min(o, c) <= max(o, c) <= h and l > 0, (sym, d)
                assert d not in rows, (sym, d)
                rows[d] = (o, h, l, c, float(r[5]))
        days = sorted(rows)
        missing = [d for d in (FIRST + timedelta(i) for i in range((LAST - FIRST).days + 1)) if d not in rows]
        with open(out / f"{sym}_1d.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["date", "open", "high", "low", "close", "volume"])
            w.writerows([d, *rows[d]] for d in days)
        print(sym, files, "files,", len(days), "days", days[0], "to", days[-1], "missing:", missing)


main(Path(sys.argv[1]), Path(sys.argv[2]))
