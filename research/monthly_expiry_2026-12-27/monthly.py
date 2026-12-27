"""Do NIFTY MONTHLY expiries pay better than weekly ones? Local 1-minute history, Jan 2022 - 22 Dec 2026, 10 lots (650), all charges,
0.5% slippage a fill. Monthly = the last expiry of its calendar month. Two groups of trades:
  DAY   on expiry day itself: in at 09:21, out 15:10
  WEEK  the contract held from its last week (1-4 trading days before expiry, 09:21) to 15:10 on expiry day, no stop
The monthly contract EARLIER than its last week is not in this data (only the nearest expiry was downloaded)."""
import os, sys, math, collections, numpy as np
os.environ["R_UNLOCK_2026"] = "1"
sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/r_strategies_2026-12-16")
import bench as b
IN, OUT, Q = 6, 355, b.QTY
E_DAYS = [x for x in b.ALL if b.EXP[x] == x]
LAST = {}
for e in sorted(set(b.EXP.values())): LAST[e[:7]] = e
MONTHLY = set(LAST.values())
def net(legs):                                           # legs: (side +1 buy / -1 sell, entry, exit)
    buy = sum((b.slip(p, 1) if s > 0 else b.slip(x, 1)) for s, p, x in legs) * Q
    sell = sum((b.slip(x, -1) if s > 0 else b.slip(p, -1)) for s, p, x in legs) * Q
    return sell - buy - b.charges(buy, sell, 2 * len(legs))
def at_exit(z, k, sd):                                   # price at 15:10 on expiry day; a strike out of the +-10 window = intrinsic value
    p = z.px(z.C, OUT, k, sd)
    return p if not math.isnan(p) else max(0.0, (z.s[OUT] - k) if sd == 0 else (k - z.s[OUT]))
def stopped(z, k, sd, p, pct, short):                    # a stop seen on the minute's extreme, filled at the NEXT minute's close
    i = z.ki(k)
    for m in range(IN, OUT):
        v = (z.H if short else z.L)[m, i, sd]
        if not math.isnan(v) and (v >= p * (1 + pct) if short else v <= p * (1 - pct)):
            return z.px(z.C, m + 1, k, sd)
    return at_exit(z, k, sd)
def job(e):
    z = b.Day(e); out = []; k = round(z.s[IN - 1] / 50) * 50
    c, p = z.px(z.O, IN, k, 0), z.px(z.O, IN, k, 1)
    if not (math.isnan(c) or math.isnan(p)):
        out += [("DAY sell ATM call+put, 25% stop each (E1)", 0, net([(-1, c, stopped(z, k, 0, c, .25, True)), (-1, p, stopped(z, k, 1, p, .25, True))])),
                ("DAY sell ATM call+put, no stop", 0, net([(-1, c, at_exit(z, k, 0)), (-1, p, at_exit(z, k, 1))])),
                ("DAY buy ATM call+put", 0, net([(1, c, at_exit(z, k, 0)), (1, p, at_exit(z, k, 1))])),
                ("DAY buy ATM call", 0, net([(1, c, at_exit(z, k, 0))])), ("DAY buy ATM put", 0, net([(1, p, at_exit(z, k, 1))]))]
    for x in [d for d in b.ALL if d < e and b.EXP[d] == e]:
        y = b.Day(x); n = y.dte
        if n > 4: continue
        k = round(y.s[IN - 1] / 50) * 50; c, p = y.px(y.O, IN, k, 0), y.px(y.O, IN, k, 1)
        if math.isnan(c) or math.isnan(p): continue
        cx, px = at_exit(z, k, 0), at_exit(z, k, 1)
        out += [("WEEK buy ATM call+put", n, net([(1, c, cx), (1, p, px)])), ("WEEK sell ATM call+put", n, net([(-1, c, cx), (-1, p, px)])),
                ("WEEK buy ATM call", n, net([(1, c, cx)])), ("WEEK buy ATM put", n, net([(1, p, px)]))]
        w, v = y.px(y.O, IN, k + 400, 0), y.px(y.O, IN, k - 400, 1)
        if not (math.isnan(w) or math.isnan(v)):
            out.append(("WEEK iron fly (sell ATM, buy 400 away)", n, net([(-1, c, cx), (-1, p, px), (1, w, at_exit(z, k + 400, 0)), (1, v, at_exit(z, k - 400, 1))])))
    return e, out
def cell(v):
    if len(v) < 3: return f"n{len(v):3d}" + " " * 38
    a = np.array(v); t = a.mean() / (a.std(ddof=1) / len(a) ** .5)
    return f"n{len(a):3d} won {np.mean(a > 0):4.0%} avg {a.mean():+8,.0f} t{t:+5.1f} worst {a.min():+9,.0f}"
if __name__ == "__main__":
    R = dict(b.pmap(job, E_DAYS)); T = collections.defaultdict(dict)
    for e, o in R.items():
        for name, n, v in o: T[(name, n)][e] = v
    print(f"{len(E_DAYS)} expiries, {sum(e in MONTHLY for e in E_DAYS)} monthly, {sum(e not in MONTHLY for e in E_DAYS)} weekly; last {E_DAYS[-1]}")
    for (name, n), r in sorted(T.items(), key=lambda q: (q[0][0][:4], q[0][0], q[0][1])):
        lab = name + (f", {n}d before" if n else "")
        M, W = [v for e, v in r.items() if e in MONTHLY], [v for e, v in r.items() if e not in MONTHLY]
        yr = " ".join(f"{sum(v for e, v in r.items() if e in MONTHLY and e[:4] == y) / 1000:+5.0f}k" for y in ("2022", "2023", "2024", "2025", "2026"))
        print(f"{lab:52s}| MONTHLY {cell(M)} | WEEKLY {cell(W)} | monthly by year {yr}")
