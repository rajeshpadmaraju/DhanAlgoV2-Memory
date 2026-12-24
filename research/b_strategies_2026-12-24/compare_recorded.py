"""The history backtest against the same strategies on our own recorded days, on the days both have (3-15 Dec 2026)."""
import pickle
from collections import defaultdict
R = pickle.load(open("recorded_trades.pkl", "rb")); H = pickle.load(open("history_trades.pkl", "rb"))
both = sorted({t["day"] for t in R} & set(H["days"])); sec = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:])   # noqa: E731
r, h = [t for t in R if t["day"] in both], [t for t in H["trades"] if t["day"] in both]
used, pairs = set(), []
for t in r:
    c = [i for i, u in enumerate(h) if i not in used and u["s"] == t["s"] and u["day"] == t["day"] and u["typ"] == t["typ"] and abs(sec(u["entry"]) - sec(t["entry"])) <= 90]
    if c: used.add(c[0]); pairs.append((t, h[c[0]]))
print(f"{len(both)} days in both ({both[0]} to {both[-1]}): recorded {len(r)} trades, history {len(h)}, the same trade in both {len(pairs)}")
print(f"net of the pairs: recorded {sum(a['net'] for a, _ in pairs):+,.0f}, history {sum(b['net'] for _, b in pairs):+,.0f}; same exit reason {sum(a['reason'] == b['reason'] for a, b in pairs)}")
print(f"{'':22} {'recorded':>16} {'history':>16}")
for s in sorted({t['s'] for t in r + h}):
    a, b = [t["net"] for t in r if t["s"] == s], [t["net"] for t in h if t["s"] == s]
    print(f"{s:22} {len(a):4} {sum(a):+11,.0f} {len(b):4} {sum(b):+11,.0f}")
print(f"{'all':22} {len(r):4} {sum(t['net'] for t in r):+11,.0f} {len(h):4} {sum(t['net'] for t in h):+11,.0f}")
print("\nonly recorded:"); P = {id(a) for a, _ in pairs}
for t in r:
    if id(t) not in P: print("  ", t["s"][:2], t["day"], t["entry"], t["typ"], f"{t['net']:+,.0f}")
print("only history:")
for i, t in enumerate(h):
    if i not in used: print("  ", t["s"][:2], t["day"], t["entry"], t["typ"], f"{t['net']:+,.0f}")
print("\npairs that differ by more than 8,000:")
for a, b in pairs:
    if abs(a["net"] - b["net"]) > 8000: print("  ", a["s"][:2], a["day"], a["entry"], a["typ"], a["strike"], b["strike"], f"in {a['p_in']}/{b['p_in']} out {a['p_out']}/{b['p_out']}", a["exit"], b["exit"], a["reason"], b["reason"])
