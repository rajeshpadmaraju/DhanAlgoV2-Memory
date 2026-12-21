"""The reverse rule seen in wall.py (chosen after looking at the same 13 touches):
top-3 wall at the level -> BREAK; no top-3 wall -> BOUNCE."""
import json
from collections import defaultdict
R = json.load(open("results.json")); F = json.load(open("wall_features.json"))
def wall(r): return F[f"{r['day']}|{r['level']}"]["rank"] <= 3
g = defaultdict(list)
for r in R["rows"]:
    pick = "break" if wall(r) else "bounce"
    if r["kind"] == pick:
        g[(r["entry"], r["rule"])].append(r)
print("entry   exit      n won      net  | without best 1 | without best 2")
for k in sorted(g):
    xs = sorted(x["net"] for x in g[k])
    print(f"{k[0]:7} {k[1]:8} {len(xs):3} {sum(x>0 for x in xs):3} {sum(xs):9.0f} | {sum(xs[:-1]):9.0f} | {sum(xs[:-2]):9.0f}")
print("\nat the touch, sell after 60 min:")
for r in g[("touch","60m")]:
    print(f"  {r['day']} {r['level']} {r['kind']:6} {r['strike']}{r['typ']} {r['t_in']}->{r['t_out']} net {r['net']:8.0f}")
