"""2026 month by month: S8, first signal on the side of today's EMA50/SMA200 cross, then stop for the day."""
from collections import defaultdict
exec(open(__file__.rsplit("/",1)[0]+"/cross_window_years.py").read().split('print(f"trades without')[0])
xs = sorted([x for x in rows if x["s"]=="S8_ADAPTIVE" and x["day"].startswith("2026")], key=lambda x: x["e"])
def pick(window):
    took, done = [], set()
    for x in xs:
        if x["day"] in done or not (x["agree"] and x["today"]) or (window and not "10:00" <= hm(x["cross"]) < "14:30"): continue
        took.append(x); done.add(x["day"])
    return took
A, B = pick(True), pick(False)
def agg(ts):
    m = defaultdict(lambda: [0,0,0.0,0,0])
    for x in ts:
        a = m[x["day"][:7]]; a[0]+=1; a[1]+= x["net"]>0; a[2]+=x["net"]; a[3]+= x["ot"]=="CE"; a[4]+= x["ot"]=="PE"
    return m
ma, mb, mall = agg(A), agg(B), agg(xs)
print("month | rule 10:00-14:30: trades won net per-trade CE/PE | rule any-time: trades won net | all S8: trades net")
for k in sorted(mall):
    a, b, c = ma[k], mb[k], mall[k]
    print(f"{k} | {a[0]:3d} {a[1]:3d} {a[2]:+10,.0f} {a[2]/a[0] if a[0] else 0:+8,.0f} {a[3]}/{a[4]} | {b[0]:3d} {b[1]:3d} {b[2]:+10,.0f} | {c[0]:3d} {c[2]:+10,.0f}")
t=lambda m:(sum(v[0] for v in m.values()),sum(v[1] for v in m.values()),sum(v[2] for v in m.values()))
print("TOTAL", t(ma), t(mb), t(mall))
best=sorted(A,key=lambda x:x["net"]); print("worst3",[(x["day"],x["ot"],round(x["net"])) for x in best[:3]],"best3",[(x["day"],x["ot"],round(x["net"])) for x in best[-3:]])
