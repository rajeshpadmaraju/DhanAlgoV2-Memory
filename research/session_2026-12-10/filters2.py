import sys, statistics, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from filters import *
b_tot, b_per, s = summ("V2 as it is", None); print(s)
def against(N, X): return lambda e, s_, o, w: (m := mom(e, s_, o, N)) is None or m > -X
def moving(N, X): return lambda e, s_, o, w: (r := rng(e, s_, N)) is not None and r >= X
def both(f, g): return lambda e, s_, o, w: f(e, s_, o, w) and g(e, s_, o, w)
G = {}
print("\n== B. not against a 30-45 min move")
for N in (20, 30, 45):
    for X in (10, 15, 20, 25, 30, 40):
        nm = f"against{N}m < {X}"; G[nm] = summ(nm, against(N, X)); print("  ", G[nm][2])
print("\n== C. market moving (30-min range)")
for X in (30, 40, 50, 60, 70):
    nm = f"range30m >= {X}"; G[nm] = summ(nm, moving(30, X)); print("  ", G[nm][2])
print("\n== B + C together")
for X in (15, 20, 30):
    for R in (40, 50, 60):
        nm = f"against30m < {X} & range30m >= {R}"; G[nm] = summ(nm, both(against(30, X), moving(30, R))); print("  ", G[nm][2])
for fam, keys in (("B", [k for k in G if k.startswith("against") and "&" not in k]), ("C", [k for k in G if k.startswith("range")]), ("B+C", [k for k in G if "&" in k]), ("all", list(G))):
    d = [G[k][0] - b_tot for k in keys]
    oos = 0; picks = []
    for day in DAYS:
        best = max(keys, key=lambda k: sum(v for dd, v in G[k][1].items() if dd != day)); oos += G[best][1][day] - b_per[day]; picks.append(f"{day[8:]}:{G[best][1][day]-b_per[day]:+,.0f}")
    print(f"\n{fam}: {sum(x>0 for x in d)}/{len(d)} settings beat V2, median {statistics.median(d):+,.0f}; leave-one-day-out total vs V2 {oos:+,.0f} | " + " ".join(picks))
