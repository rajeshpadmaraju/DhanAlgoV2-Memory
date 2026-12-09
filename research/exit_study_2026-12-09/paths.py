"""Per-trade tick paths: LTP of the traded contract from entry to 15:00, plus bid from the 30s snapshots."""
import gzip, json, pickle, bisect
from datetime import datetime
from pathlib import Path
REC = Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data/recordings")
HERE = Path(__file__).parent
trades = json.loads((HERE / "trades.json").read_text())
TICK_DAYS = ["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09"]
out = []
for day in sorted({t["day"] for t in trades}):
    day_tr = [t for t in trades if t["day"] == day]
    sids = {t["sid"] for t in day_tr}
    ticks = {s: [] for s in sids}
    f = REC / f"ticks-{day}.csv.gz"
    if day in TICK_DAYS and f.exists():
        with gzip.open(f, "rt") as fh:
            for line in fh:
                p = line.split(",")
                if p[1] in ticks:
                    try: ticks[p[1]].append((int(p[0]) / 1000.0, float(p[2])))
                    except ValueError: pass
    # snapshots: (ts, ltp, bid, spot) for the contract
    snaps = {s: [] for s in sids}
    for line in open(REC / f"snapshots-{day}.jsonl"):
        s = json.loads(line); ts = datetime.fromisoformat(s["ts"]).timestamp()
        for pt in s["points"]:
            for side in ("ce", "pe"):
                sid = str(pt.get(side + "_sid") or "")
                if sid in snaps:
                    snaps[sid].append((ts, pt[side + "_ltp"], pt.get(side + "_bid") or 0.0, s["spot"]))
    for t in day_tr:
        t0 = datetime.fromisoformat(t["entry_time"]).timestamp()
        t1 = datetime.fromisoformat(t["exit_time"]).timestamp()
        end = datetime.fromisoformat(t["entry_time"][:11] + "15:00:00" + t["entry_time"][19:]).timestamp()
        tk = [(ts - t0, px) for ts, px in ticks[t["sid"]] if t0 <= ts <= end]
        sn = [(ts - t0, ltp, bid, spot) for ts, ltp, bid, spot in snaps[t["sid"]] if t0 - 1 <= ts <= end]
        src = "ticks" if len(tk) > 20 else "snap30s"
        path = tk if src == "ticks" else [(a, b) for a, b, _, _ in sn]
        out.append(dict(t, hold=t1 - t0, path=path, snaps=sn, src=src))
        print(day, t["entry_time"][11:19], t["strike"], t["opt"], "entry", t["entry"], "exit", t["exit"], t["reason"], "net", round(t["net"]), src, len(path))
pickle.dump(out, open(HERE / "paths.pkl", "wb"))
