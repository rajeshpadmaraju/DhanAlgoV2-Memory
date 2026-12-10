import json, pickle, sys, bisect, statistics
from datetime import datetime
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
from app.modules.strategies.charges import compute_charges
H = Path(__file__).parent
T = pickle.load(open(H / "paths.pkl", "rb")); DAYS = sorted({t["day"] for t in T}); Q = 650
SN = {}
for d in DAYS:
    ss = [json.loads(l) for l in open(f"data/recordings/snapshots-{d}.jsonl")]
    for s in ss: s["pt"] = {p["strike"]: p for p in s["points"]}
    SN[d] = ([datetime.fromisoformat(s["ts"]).timestamp() for s in ss], ss)
def net(buy, sell): return (sell - buy) * Q - compute_charges(buy * Q, sell * Q, 2)["total"]
print("== Idea 1: when a fade exits on wall collapse, BUY THE OPPOSITE option (go with the break), hold N min, stop 15%")
for only_losers in (False, True):
    for hold in (5, 10, 15):
        per = {}; n = 0; w = 0
        for t in T:
            if t["reason"] != "wall_collapse_exit" or (only_losers and t["net"] >= 0): continue
            st, ss = SN[t["day"]]; t1 = datetime.fromisoformat(t["exit_time"]).timestamp(); i = bisect.bisect_left(st, t1)
            if i >= len(ss): continue
            s = ss[i]; side = "pe" if t["opt"] == "CE" else "ce"; p = s["pt"].get(s["atm"])
            if not p or not p.get(side + "_ask"): continue
            buy = p[side + "_ask"]; k = s["atm"]; sell = None
            for j in range(i + 1, len(ss)):
                q = ss[j]["pt"].get(k); bid = (q or {}).get(side + "_bid") or 0
                if bid <= 0: continue
                if bid <= buy * 0.85 or st[j] - t1 >= hold * 60 or ss[j]["ts"][11:16] >= "15:00": sell = bid; break
            if sell is None: continue
            x = net(buy, sell); per[t["day"]] = per.get(t["day"], 0) + x; n += 1; w += x > 0
        print(f"   {'after LOSING fades only' if only_losers else 'after every wall-collapse exit':30s} hold {hold:2d}m: {sum(per.values()):+9,.0f} | {n} trades, win {w/max(n,1):.0%} | days +/-: {sum(v>0 for v in per.values())}/{sum(v<0 for v in per.values())} | " + " ".join(f"{d[8:]}:{per.get(d,0):+7,.0f}" for d in DAYS))
print("\n== Idea 2: breakout (new 30-min high/low -> buy ATM with the move; 20% stop, 20% trail after +10%, 10 min) on every day, 09:45-12:30 and 09:45-14:30")
sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research")
import io, contextlib
src = open("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/expiry_breakout_backtest.py").read().split('if __name__')[0]
src = src.replace('DAYS=["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08"]', 'DAYS=' + repr(DAYS))
ns = {}; exec(src, ns)
for end, lab in ((750, "to 12:30"), (870, "to 14:30")):
    per = {d: sum(t["net"] for t in ns["run"](ns["DATA"][d], L=30, buf=0, stop=0.20, hold=10, end=end)) for d in DAYS}
    print(f"   {lab}: total {sum(per.values()):+9,.0f} | " + " ".join(f"{d[8:]}{'*' if d in ('2026-12-01','2026-12-08') else ''}:{per[d]:+7,.0f}" for d in DAYS) + "   (* = expiry day)")
