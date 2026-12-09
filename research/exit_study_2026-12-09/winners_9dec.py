"""9 Dec live trades: how high did each option go before and after the real sale? (1300 qty)"""
import json, sys, bisect
from datetime import datetime, timezone, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
import tick_replay as tr
IST = timezone(timedelta(hours=5, minutes=30))
DAY = "2026-12-09"
live = json.load(open(Path(__file__).parent / "live-2026-12-09.json"))
P = live["positions"]; P = list(P.values()) if isinstance(P, dict) else P
pos = sorted([p for p in P if p["bought_qty"] > 0], key=lambda p: p["opened_at"])
ticks = tr.load_ticks(DAY)
def seg(sid, a, b):
    T, X = ticks[sid]; i, j = bisect.bisect_left(T, a), bisect.bisect_right(T, b); return list(zip(T[i:j], X[i:j]))
def hhmmss(ts): return datetime.fromtimestamp(ts, IST).strftime("%H:%M:%S")
eod = datetime.fromisoformat(f"{DAY}T15:00:00+05:30").timestamp()
print("entry    option      buy    sell  P&L      | best BEFORE the sale        | after the sale: best in 5m / 15m / to 15:00          | low in 15m")
for p in pos:
    sid, q = p["security_id"], p["bought_qty"]; buy = p["bought_value"] / q; sell = p["sold_value"] / p["sold_qty"]
    t0 = datetime.fromisoformat(p["opened_at"]).timestamp(); t1 = datetime.fromisoformat(p["closed_at"]).timestamp()
    before = seg(sid, t0, t1); bt, bp = max(before, key=lambda x: x[1])
    out = []
    for m in (5, 15, None):
        s = seg(sid, t1, t1 + m * 60 if m else eod); at, ap = max(s, key=lambda x: x[1]); out.append((at, ap))
    lo = min(x[1] for x in seg(sid, t1, t1 + 900))
    who = "you " if p["exit_reason"] == "sold_outside" else "algo"
    print(f'{p["opened_at"][11:19]} {p["label"][6:14]} {buy:7.2f} {sell:7.2f} {(sell-buy)*q:+8,.0f} {who}| {bp:7.2f} at {hhmmss(bt)} ({(bp-sell)*q:+8,.0f}) | '
          + " / ".join(f'{ap:7.2f} {hhmmss(at)[:5]} ({(ap-sell)*q:+8,.0f})' for at, ap in out) + f' | {lo:7.2f} ({(lo-sell)*q:+8,.0f})  sold {p["closed_at"][11:19]}')
