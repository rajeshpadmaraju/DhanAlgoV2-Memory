import json, pickle, sys, bisect, statistics, math
from datetime import datetime
from pathlib import Path
H = Path(__file__).parent
T = pickle.load(open(H / "paths.pkl", "rb"))
DAYS = sorted({t["day"] for t in T})
SN = {}
for d in DAYS:
    ss = [json.loads(l) for l in open(f"data/recordings/snapshots-{d}.jsonl")]
    SN[d] = ([datetime.fromisoformat(s["ts"]).timestamp() for s in ss], [s["spot"] for s in ss], ss)
rows = []
for d in DAYS:
    st, sp, ss = SN[d]; prev_net = None; prev_exit = None; n = 0; cum = 0
    for t in [x for x in T if x["day"] == d]:
        t0 = datetime.fromisoformat(t["entry_time"]).timestamp(); i = bisect.bisect_right(st, t0) - 1
        sgn = 1 if t["opt"] == "CE" else -1
        def back(m):
            j = bisect.bisect_left(st, t0 - m * 60); return sp[j:i + 1]
        w30 = back(30); w15 = back(15); w60 = back(60)
        day = sp[:i + 1]
        f = dict(day=d[8:], time=t["entry_time"][11:16], opt=t["opt"], net=t["net"], hold=t["hold"] / 60,
                 minute=int(t["entry_time"][11:13]) * 60 + int(t["entry_time"][14:16]),
                 dist=abs(t["entry_spot"] - t["wall"]), prem=t["entry"],
                 mom15=sgn * (sp[i] - w15[0]), mom30=sgn * (sp[i] - w30[0]), mom60=sgn * (sp[i] - w60[0]),
                 rng30=max(w30) - min(w30), rng60=max(w60) - min(w60), rng15=max(w15) - min(w15),
                 dayrng=max(day) - min(day), from_open=sgn * (sp[i] - sp[0]),
                 pos_in_day=(sp[i] - min(day)) / (max(day) - min(day) + 1e-9) if sgn == 1 else (max(day) - sp[i]) / (max(day) - min(day) + 1e-9),
                 nth=n, prev_loss=(prev_net is not None and prev_net < 0), cum_before=cum,
                 since_prev=(t0 - prev_exit) / 60 if prev_exit else 999,
                 mfe=max(px for dt, px in t["path"] if dt <= t["hold"]) / t["entry"] - 1,
                 mae=min(px for dt, px in t["path"] if dt <= t["hold"]) / t["entry"] - 1)
        rows.append(f); n += 1; cum += t["net"]; prev_net = t["net"]; prev_exit = t0 + t["hold"]
pickle.dump(rows, open(H / "features.pkl", "wb"))
nets = [r["net"] for r in rows]
m, sd = statistics.mean(nets), statistics.stdev(nets)
print(f"S1_FADE_V2, {len(rows)} trades on {len(DAYS)} days at 10 lots: total {sum(nets):+,.0f}, mean {m:+,.0f}/trade, st.dev {sd:,.0f}, t-stat {m/(sd/math.sqrt(len(nets))):.2f}")
w = [x for x in nets if x > 0]; l = [x for x in nets if x <= 0]
print(f"   winners {len(w)} avg {statistics.mean(w):+,.0f} | losers {len(l)} avg {statistics.mean(l):+,.0f} | win rate {len(w)/len(nets):.0%}")
print("   per day:", {d[8:]: round(sum(r['net'] for r in rows if r['day']==d[8:])) for d in DAYS})
print(f"   MFE (best point in the trade) median {statistics.median(r['mfe'] for r in rows):+.1%}; losers' MFE median {statistics.median(r['mfe'] for r in rows if r['net']<=0):+.1%}; winners' MAE median {statistics.median(r['mae'] for r in rows if r['net']>0):+.1%}")
def split(key, cuts, fmt="{:.0f}"):
    print(f"\n by {key}:")
    edges = [-1e9] + cuts + [1e9]
    for a, b in zip(edges, edges[1:]):
        g = [r for r in rows if a <= r[key] < b]
        if g:
            ds = {}
            for r in g: ds[r["day"]] = ds.get(r["day"], 0) + r["net"]
            print(f"   {('<'+fmt.format(b)) if a==-1e9 else ('>='+fmt.format(a)) if b==1e9 else fmt.format(a)+'..'+fmt.format(b):>12s}: {len(g):2d} trades, win {sum(r['net']>0 for r in g)/len(g):4.0%}, total {sum(r['net'] for r in g):+9,.0f}, avg {statistics.mean(r['net'] for r in g):+7,.0f} | days +/-: {sum(v>0 for v in ds.values())}/{sum(v<0 for v in ds.values())}")
split("rng30", [30, 45, 60]); split("rng60", [50, 75, 100]); split("rng15", [20, 30, 45])
split("mom15", [-20, -5, 5, 20]); split("mom30", [-30, -10, 10, 30])
split("dist", [40, 55, 70]); split("minute", [660, 720, 780]); split("prem", [100, 150, 200])
split("dayrng", [100, 150, 200]); split("pos_in_day", [0.25, 0.5, 0.75], "{:.2f}"); split("nth", [1, 2, 4]); split("since_prev", [20, 30, 60])
print("\n by option side:", {o: (sum(1 for r in rows if r['opt']==o), round(sum(r['net'] for r in rows if r['opt']==o))) for o in ("CE","PE")})
print(" after a losing trade:", (sum(1 for r in rows if r['prev_loss']), round(sum(r['net'] for r in rows if r['prev_loss']))), "| after a winner / first:", (sum(1 for r in rows if not r['prev_loss']), round(sum(r['net'] for r in rows if not r['prev_loss']))))
