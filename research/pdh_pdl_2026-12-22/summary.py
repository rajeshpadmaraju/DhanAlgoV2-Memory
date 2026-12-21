import json
from collections import defaultdict
R = json.load(open("results.json"))
print("TOUCHES (points: + = went THROUGH the level, - = bounced back)")
print(f"{'day':10} {'lvl':3} {'from':5} {'time':8} {'level':>9} {'5m':>6} {'15m':>6} {'30m':>6} {'60m':>6} {'max thru 30m':>12} {'max back 30m':>12}")
for m in R["moves"]:
    print(f"{m['day']:10} {m['level']:3} {m['side']:5} {m['t']:8} {m['lvl']:9.2f} {m['m5']:6.1f} {m['m15']:6.1f} {m['m30']:6.1f} {m['m60']:6.1f} {m['through30']:12.1f} {m['back30']:12.1f}")
mv = R["moves"]
for k in ("m15","m30","m60"):
    th = sum(1 for m in mv if m[k] > 0)
    print(k, f"through {th} / back {len(mv)-th}, avg {sum(m[k] for m in mv)/len(mv):+.1f} pts")
print("\nOPTION TRADES, 5 lots, after charges")
g = defaultdict(list)
for r in R["rows"]:
    g[(r["kind"], r["entry"], r["rule"])].append(r)
print(f"{'kind':7} {'entry':8} {'exit':9} {'n':>3} {'won':>4} {'net':>10} {'per trade':>10} {'best':>9} {'worst':>9}")
for k in sorted(g):
    xs = g[k]; net = [x["net"] for x in xs]
    print(f"{k[0]:7} {k[1]:8} {k[2]:9} {len(xs):3} {sum(n>0 for n in net):4} {sum(net):10.0f} {sum(net)/len(xs):10.0f} {max(net):9.0f} {min(net):9.0f}")
src = defaultdict(int)
for r in R["rows"]: src[r["src"]] += 1
print(dict(src))
