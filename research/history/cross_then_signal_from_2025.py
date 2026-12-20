"""'First the EMA50/SMA200 cross, then the signal on the same side' (S8, S12, 2026, 16 Dec retest trades)."""
import pickle, statistics as st, datetime as dt
from collections import defaultdict
exec(open("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/history/trend_filter_from_2025.py").read().split("r = pickle.load")[0])

# index of the last EMA50/SMA200 cross at or before each minute (the cross minute = first minute on the new side)
last_cross = [None] * len(times); j = None
for i in range(1, len(times)):
    if None not in (e50[i], s200[i], e50[i-1], s200[i-1]) and (e50[i-1] > s200[i-1]) != (e50[i] > s200[i]):
        j = i
    last_cross[i] = j
day_of = lambda i: dt.datetime.utcfromtimestamp(times[i]).date()

r = pickle.load(open(PKL, "rb"))
rows = []
for day, (trades, _) in r.items():
    if day.startswith("2026"):
        for t in trades:
            if t["s"] in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
                i = trend(t["e"])[1]; j = last_cross[i]
                agree = (e50[i] > s200[i]) == (t["ot"] == "CE")
                rows.append(t | {"day": day, "agree": agree, "cross": j, "since": (i - j) if j is not None else 10**6,
                                 "today": j is not None and day_of(j) == day_of(i)})

def line(name, xs):
    if not xs:
        return f"{name:44s}     0 trades"
    net = [x["net"] for x in xs]; n = len(net); sd = st.pstdev(net) if n > 1 else 0
    return (f"{name:44s} {n:5d} trades  {sum(v > 0 for v in net)/n:5.1%} won  net {sum(net):>11,.0f}  "
            f"per trade {st.mean(net):>7,.0f}  t {st.mean(net)/(sd/n**0.5) if sd else 0:5.1f}  months+ {months_pos(xs)}")
def months_pos(xs):
    m = defaultdict(float)
    for x in xs: m[x["day"][:7]] += x["net"]
    return f"{sum(v > 0 for v in m.values())}/{len(m)}"

def first_after_cross(xs):
    seen, out = set(), []
    for x in sorted(xs, key=lambda x: x["e"]):
        k = (x["s"], x["cross"])
        if k not in seen:
            seen.add(k); out.append(x)
    return out

for s in ("S8_ADAPTIVE", "S12_SNAP_BACK", "both"):
    xs = [x for x in rows if s == "both" or x["s"] == s]
    ok = [x for x in xs if x["agree"]]
    print(f"== {s} (2026, 10 lots = 650 qty, after charges) ==")
    print(line("all trades", xs))
    print(line("A. last cross on the signal's side (any day)", ok))
    print(line("B. ...and that cross happened today", [x for x in ok if x["today"]]))
    print(line("C. only the first signal after each cross", first_after_cross(ok)))
    print(line("D. signal within 60 min after the cross", [x for x in ok if x["since"] <= 60]))
    print(line("D. signal within 30 min after the cross", [x for x in ok if x["since"] <= 30]))
    print(line("   (cross today, but signal against it)", [x for x in xs if not x["agree"] and x["today"]]))
    print()
crosses = sum(1 for i in range(1, len(times)) if last_cross[i] == i and times[i] >= 1767225600)
print(f"EMA50/SMA200 crosses on 1-minute candles in 2026: {crosses} (about {crosses/240:.1f} a day)")
