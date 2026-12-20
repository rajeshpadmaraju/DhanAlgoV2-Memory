"""S8 and S12 trades of 2026 (16 Dec retest), taken only when EMA50 vs SMA200 on 1-minute candles points the signal's
way: CE when EMA50 > SMA200, PE when EMA50 < SMA200. Values of the last FINISHED minute before the entry."""
import pickle, statistics as st, datetime as dt
from collections import defaultdict
exec(open("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/history/trend_filter.py").read().split("r = pickle.load")[0])  # candles, ema/sma, trend()

r = pickle.load(open(PKL, "rb"))
rows = []
for day, (trades, _) in r.items():
    if day.startswith("2026"):
        for t in trades:
            if t["s"] in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
                i = trend(t["e"])[1]
                up = e50[i] > s200[i]
                rows.append(t | {"day": day, "agree": up == (t["ot"] == "CE"), "gap": e50[i] - s200[i]})

def line(name, xs):
    if not xs:
        return f"{name:30s}     0 trades"
    net = [x["net"] for x in xs]; n = len(net); sd = st.pstdev(net) if n > 1 else 0
    return (f"{name:30s} {n:5d} trades  {sum(v > 0 for v in net)/n:5.1%} won  net {sum(net):>11,.0f}  "
            f"per trade {st.mean(net):>7,.0f}  t {st.mean(net)/(sd/n**0.5) if sd else 0:5.1f}  on {len({x['day'] for x in xs})} days")

for s in ("S8_ADAPTIVE", "S12_SNAP_BACK", "both"):
    xs = [x for x in rows if s == "both" or x["s"] == s]
    print(f"== {s} (2026, 1 Jan - 15 Dec; 10 lots = 650 qty, after charges) ==")
    print(line("all trades (as built)", xs))
    print(line("TAKEN: EMA50/SMA200 agrees", [x for x in xs if x["agree"]]))
    print(line("skipped: EMA50/SMA200 against", [x for x in xs if not x["agree"]]))
    for side in ("CE", "PE"):
        print(line(f"  taken {side}", [x for x in xs if x["agree"] and x["ot"] == side]))
        print(line(f"  skipped {side}", [x for x in xs if not x["agree"] and x["ot"] == side]))
    print()

print("== Month by month, net ₹ (trades) ==")
cols = (("S8 all", lambda x: x["s"] == "S8_ADAPTIVE"), ("S8 taken", lambda x: x["s"] == "S8_ADAPTIVE" and x["agree"]),
        ("S12 all", lambda x: x["s"] == "S12_SNAP_BACK"), ("S12 taken", lambda x: x["s"] == "S12_SNAP_BACK" and x["agree"]))
by = defaultdict(lambda: defaultdict(float)); cnt = defaultdict(lambda: defaultdict(int))
for x in rows:
    for c, f in cols:
        if f(x): by[x["day"][:7]][c] += x["net"]; cnt[x["day"][:7]][c] += 1
print("month    " + "".join(f"{c:>20s}" for c, _ in cols))
for m in sorted(by):
    print(m + "  " + "".join(f"{by[m][c]:>13,.0f} ({cnt[m][c]:3d})" for c, _ in cols))
print("months positive:", ", ".join(f"{c} {sum(by[m][c] > 0 for m in by)} of {len(by)}" for c, _ in cols))
print("first half (Jan-Jun) / second half (Jul-Dec), taken:",
      ", ".join(f"{s} {sum(x['net'] for x in rows if x['s']==s and x['agree'] and x['day'][5:7]<='06'):,.0f} / "
                f"{sum(x['net'] for x in rows if x['s']==s and x['agree'] and x['day'][5:7]>'06'):,.0f}" for s in ("S8_ADAPTIVE", "S12_SNAP_BACK")))

print("\n== Taken trades by how far apart EMA50 and SMA200 were (points) ==")
for s in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
    for lo, hi in ((0, 10), (10, 25), (25, 1e9)):
        print(line(f"{s[:3]} gap {lo}-{hi if hi < 1e9 else '+'}", [x for x in rows if x["s"] == s and x["agree"] and lo <= abs(x["gap"]) < hi]))

print("\n== Why the taken trades ended ==")
for s in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
    why = defaultdict(lambda: [0, 0.0])
    for x in rows:
        if x["s"] == s and x["agree"]:
            why[x["why"]][0] += 1; why[x["why"]][1] += x["net"]
    print(s + ":", ", ".join(f"{k} {v[0]} ({v[1]:,.0f})" for k, v in sorted(why.items(), key=lambda kv: -kv[1][0])))
