"""Our own strategies' saved backtest trades (10 lots, after costs), split: the week that ends in a monthly expiry against other weeks.
S8 2022-2026, S12 and the S1-S17 retest 2025-2026, S18's rule 2022-2026 (the study's simulation, two October days it came from left out)."""
import json, os, pickle, sys, collections, numpy as np
os.environ["R_UNLOCK_2026"] = os.environ["FINDER_2026"] = "1"
R = "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/"; H = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/"
sys.path[:0] = [R + "r_strategies_2026-12-16", R + "october_pattern_2026-12-26"]
import bench as b
from monthly import MONTHLY
def cell(v):
    if len(v) < 3: return f"n{len(v):4d}".ljust(44)
    a = np.array(v, float); return f"n{len(a):4d} won {np.mean(a > 0):4.0%} avg {a.mean():+7,.0f} t{a.mean() / (a.std(ddof=1) / len(a) ** .5):+5.1f} total {a.sum():+11,.0f}"
def show(name, T):                                        # T: (day, net)
    T = [(x, v) for x, v in T if x in b.EXP]
    m, w = [v for x, v in T if b.EXP[x] in MONTHLY], [v for x, v in T if b.EXP[x] not in MONTHLY]
    print(f"{name:34s}| MONTHLY week {cell(m)} | WEEKLY weeks {cell(w)}")
    m, w = [v for x, v in T if b.EXP[x] == x and x in MONTHLY], [v for x, v in T if b.EXP[x] == x and x not in MONTHLY]
    if m: print(f"{'   on the expiry day only':34s}| MONTHLY      {cell(m)} | WEEKLY       {cell(w)}")
if __name__ == "__main__":
    A = pickle.load(open(H + "s8v2_5y_main.pkl", "rb"))[0]; show("S8 (live) 2022-2026", [(t[0], t[6]) for t in A])
    import near; near.VAR = {"base": {}}
    J = [x for i, x in enumerate(near.names) if i >= 6 and x in near.have and (~np.isnan(near.C[x][:, 3])).sum() >= 370 and b.Day(x).dte <= 1]
    N = [o for r in b.pmap(near.job, J) for o in r if o[2] <= 1 and o[1] not in ("2026-10-19", "2026-10-26")]; show("S18 rule 2022-2026", [(o[1], o[8]) for o in N])
    S = json.load(open(R + "s12_backtest_2026-12-27/trades_years.json")); show("S12 2025-2026", [(t["day"], t["net"]) for v in S.values() for t in v])
    Q = collections.defaultdict(list)
    for x, v in pickle.load(open(H + "retest.pkl", "rb")).items():
        for t in v[0]: Q[t["s"]].append((x, t["net"]))
    for s in sorted(Q, key=lambda s: int("".join(c for c in s.split("_")[0] if c.isdigit()))): show(s + " 2025-26", Q[s])
