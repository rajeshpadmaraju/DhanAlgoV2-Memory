"""Which Dhan calls the 2-4 week test needs. Per monthly expiry: buy/sell at 09:21, 20 / 15 / 10 trading days before it (4 / 3 / 2 weeks), at the
nearest 100-strike, with wings 400 away; the same strikes again 15, 10 and 5 trading days before expiry (to sell or buy back early).
A strike more than 10 steps from the money is not served: its nearest served strike is asked instead ("edge").
Writes hold_jobs.json: {"plan": [...], "calls": [[day, expiryCode, CALL/PUT, offset], ...]}, newest expiry first."""
import json, os, sys
os.environ["R_UNLOCK_2026"] = os.environ["FINDER_2026"] = "1"
R = "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/"; sys.path[:0] = [R + "r_strategies_2026-12-16", R + "strategy_finder"]
import numpy as np, bench as b, data as D
from monthly import MONTHLY
C = D.nifty("2022-01-01", "2026-12-24"); CAL = b.CAL; ENTRY, MARK, WING = (20, 15, 10), (15, 10, 5), 400
exps = sorted(e for e in MONTHLY if e <= CAL[-1])
def spot(x):                                              # NIFTY at the close of the 09:20 candle
    c = C[x][:6, 3]; c = c[~np.isnan(c)]; return float(c[-1])
def main():
    plan, calls, seen = [], [], set()
    def ask(x, code, ot, k):
        off = round((k - round(spot(x) / 50) * 50) / 50); o = max(-10, min(10, off)); key = (x, code, ot, o)
        if key not in seen: seen.add(key); calls.append(list(key))
        return dict(day=x, code=code, off=o, edge=o != off)
    for i in range(len(exps) - 1, -1, -1):
        e = exps[i]; at = CAL.index(e); prev = exps[i - 1] if i else "2021-12-30"
        for n in ENTRY:
            if at - n < 0 or CAL[at - n] not in C: continue
            x = CAL[at - n]; code = lambda y: 2 if y <= prev else 1; k = round(spot(x) / 100) * 100
            p = dict(exp=e, n=n, day=x, k=k, spot=spot(x), legs={"CE": ask(x, code(x), "CALL", k), "PE": ask(x, code(x), "PUT", k), "CEw": ask(x, code(x), "CALL", k + WING), "PEw": ask(x, code(x), "PUT", k - WING)}, marks={})
            for m in MARK:
                y = CAL[at - m]
                if m < n and y in C: p["marks"][m] = {s: ask(y, code(y), t, k) for s, t in (("CE", "CALL"), ("PE", "PUT"))}
            plan.append(p)
    json.dump(dict(plan=plan, calls=calls), open("hold_jobs.json", "w"))
    print(len(exps), "monthly expiries,", len(plan), "entries,", len(calls), "calls; code 2 used", sum(c[1] == 2 for c in calls), "| marks beyond 500 points:", sum(l["edge"] for p in plan for m in p["marks"].values() for l in m.values()) // 2, "of", sum(len(p["marks"]) for p in plan))
if __name__ == "__main__": main()
