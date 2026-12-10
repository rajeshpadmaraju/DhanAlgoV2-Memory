import pickle, statistics
from pathlib import Path
R = pickle.load(open(Path(__file__).parent / "features.pkl", "rb"))
DAYS = sorted({r["day"] for r in R})
base = {d: sum(r["net"] for r in R if r["day"] == d) for d in DAYS}
print("V2 as it is:", sum(base.values()), base)
def test(label, stop_fn):
    per = {}; kept = 0
    for d in DAYS:
        seq = [r["net"] for r in R if r["day"] == d]; out = []
        for n in seq:
            if stop_fn(out): break
            out.append(n)
        per[d] = sum(out); kept += len(out)
    tot = sum(per.values())
    print(f"{label:46s} {tot:+9,.0f} ({tot-sum(base.values()):+8,.0f}) trades {kept:2d} | worst day {min(per.values()):+8,.0f} | days better/worse {sum(per[d]>base[d]+1 for d in DAYS)}/{sum(per[d]<base[d]-1 for d in DAYS)} | " + " ".join(f"{d}:{per[d]:+7,.0f}" for d in DAYS))
def consec(k): return lambda out: len(out) >= k and all(x <= 0 for x in out[-k:])
for k in (2, 3, 4): test(f"stop for the day after {k} losing trades in a row", consec(k))
for x in (5000, 8000, 10000, 15000, 20000): test(f"stop for the day once the day is down {x:,}", lambda out, x=x: sum(out) <= -x)
for k in (2, 3): test(f"stop after {k} losing trades in total", lambda out, k=k: sum(1 for v in out if v <= 0) >= k)
for k in (3, 4, 5, 6): test(f"at most {k} trades a day", lambda out, k=k: len(out) >= k)
for x in (10000, 15000, 20000): test(f"stop once the day is UP {x:,} (bank it)", lambda out, x=x: sum(out) >= x)
