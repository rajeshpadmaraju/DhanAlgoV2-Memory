"""Built strategies through the engine (engine_history.py) vs the research backtest (a4_versions.py)."""
import os, sys, pickle
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ["R_UNLOCK_2026"] = "1"
from a4_versions import prepare, sim, BASE  # noqa: E402

E = pickle.load(open(os.path.join(HERE, "engine_history_trades.pkl"), "rb"))
D = prepare()
RES = {"A4_LEVEL_WALL_CONFIRM": BASE, "A4_CONFIRM_5M_V1": dict(BASE, win=5), "A4_WALL_25_V2": dict(BASE, near=25),
       "A4_HOLD_30M_V3": dict(BASE, hold=30), "A4_HOLD_1515_V4": dict(BASE, hold="1515"),
       "A4_TARGET_30_V5": dict(BASE, tgt=30), "A4_OPPOSITE_V6": dict(BASE, rule="usual")}
NAMES = {"A4_LEVEL_WALL_CONFIRM": "A4", "A4_CONFIRM_5M_V1": "A4 V1 confirm 5m", "A4_WALL_25_V2": "A4 V2 wall 25",
         "A4_HOLD_30M_V3": "A4 V3 hold 30", "A4_HOLD_1515_V4": "A4 V4 to 15:15", "A4_TARGET_30_V5": "A4 V5 target 30",
         "A4_OPPOSITE_V6": "A4 V6 opposite", "A1_LEVEL_WALL_60M": "A1", "A2_LEVEL_WALL_30M": "A2", "A3_LEVEL_WALL_15M": "A3",
         "A5_LEVEL_WALL_PTS15": "A5", "A6_LEVEL_WALL_PTS20": "A6"}
PER = (("2025", "2025-01-01", "2026-01-01"), ("2026 Jan-Nov", "2026-01-01", "2026-12-01"), ("2026 Dec 1-15", "2026-12-01", "2027"))


def st(rows):
    """rows: (day, net)"""
    if not rows:
        return dict(n=0, won=0, net=0, wo5=0, mpos=0, mn=0, dd=0)
    nets = np.array([r[1] for r in rows]); byd, bym = defaultdict(float), defaultdict(float)
    for d, n in rows:
        byd[d] += n; bym[d[:7]] += n
    v = sorted(byd.values()); eq = np.cumsum([byd[d] for d in sorted(byd)])
    dd = float(np.max(np.maximum.accumulate(np.concatenate([[0], eq]))[1:] - eq))
    return dict(n=len(rows), won=np.mean(nets > 0), net=nets.sum(), wo5=sum(v[:-5]), mpos=sum(x > 0 for x in bym.values()), mn=len(bym), dd=dd)


print("BUILT STRATEGIES THROUGH THE REAL ENGINE, 2025-2026 history (real Dhan data), 10 lots, after charges")
print(f"  {'strategy':18} {'period':14} {'n':>4} {'won':>4} {'engine net':>11} {'w/o best5':>10} {'mo+':>6} {'drawdown':>9} | {'research':>10} {'n':>4}")
for sid, name in NAMES.items():
    eng = [(t["day"], t["net"]) for t in E if t["s"] == sid]
    res = [(d, n) for d, n, *_ in sim(D, RES[sid])] if sid in RES else None
    for per, lo, hi in PER:
        a = st([r for r in eng if lo <= r[0] < hi])
        b = st([r for r in res if lo <= r[0] < hi]) if res is not None else None
        print(f"  {name:18} {per:14} {a['n']:4} {a['won']:4.0%} {a['net']:11.0f} {a['wo5']:10.0f} {a['mpos']:2}/{a['mn']:<3} {a['dd']:9.0f} | "
              + (f"{b['net']:10.0f} {b['n']:4}" if b else f"{'-':>10}"))
    print()

print("A4 V2 (wall within 25) by month, engine")
v2 = [t for t in E if t["s"] == "A4_WALL_25_V2"]
bym = defaultdict(lambda: [0, 0, 0.0])
for t in v2:
    m = bym[t["day"][:7]]; m[0] += 1; m[1] += t["net"] > 0; m[2] += t["net"]
run = 0
for mo in sorted(bym):
    run += bym[mo][2]
    print(f"  {mo} {bym[mo][0]:3} trades {bym[mo][1]:3} won {bym[mo][2]:10.0f}  running {run:10.0f}")
best = sorted(v2, key=lambda t: -t["net"])[:5]
print("  best 5 trades: " + ", ".join(f"{t['day']} {t['sig']} {t['net']:.0f}" for t in best))

print("\nV2 trade-by-trade: engine vs research, same day and same direction")
r2 = sim(D, RES["A4_WALL_25_V2"])
rd = defaultdict(list)
for d, n, kind, wall, *_ in r2:
    rd[d].append((kind, n))
ed = defaultdict(list)
for t in v2:
    ed[t["day"]].append((t["sig"].split("_")[2], t["net"]))
days = sorted(set(rd) | set(ed))
both = [d for d in days if d in rd and d in ed]
same = [d for d in both if sorted(k for k, _ in rd[d]) == sorted(k for k, _ in ed[d])]
print(f"  days with a trade: research {len(rd)}, engine {len(ed)}, both {len(both)}, same direction(s) {len(same)}")
diff = [(d, sum(n for _, n in ed[d]) - sum(n for _, n in rd[d])) for d in same]
print(f"  on the same-direction days: engine minus research total {sum(x for _, x in diff):.0f}, median per day {np.median([x for _, x in diff]):.0f}")
only_r = [(d, rd[d]) for d in days if d in rd and d not in ed]
only_e = [(d, ed[d]) for d in days if d in ed and d not in rd]
print(f"  research only: {len(only_r)} days, net {sum(n for _, l in only_r for _, n in l):.0f}; engine only: {len(only_e)} days, net {sum(n for _, l in only_e for _, n in l):.0f}")
