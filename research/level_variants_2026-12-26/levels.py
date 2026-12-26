"""A4 V6 with other definitions of "the high and the low" (26 Dec 2026, the user's idea after the
23 Dec paper trade on a high built from 11:26 onward).

Same engine rules as a4_versions.sim (confirmed entry within 15 min, ATM, 60 minutes or 15:15,
one trade per level per day, day stop, 10 lots, 0.5% slippage, Dhan charges). Only the level changes.
Data: Dhan's own 1-minute NIFTY candles + Dhan option history, 2025 and 2026 (to 24 Dec).
Chosen on 2025, checked on 2026.
"""
import os, sys, pickle
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pdh_pdl_2026-12-22"))
sys.path.insert(0, os.path.join(HERE, "..", "r_strategies_2026-12-16"))
os.environ["R_UNLOCK_2026"] = "1"
from history import nifty, ffill  # noqa: E402
from bench import ALL, day  # noqa: E402
from a4_versions import ranks, sim, BASE  # noqa: E402

CACHE = os.path.join(HERE, "days.pkl")


def win(a, b):          # yesterday's high/low between minutes a and b (from 09:15)
    return lambda P, c: (np.nanmax(P[-1][a:b, 1]), np.nanmin(P[-1][a:b, 2]), 1, False)


def ndays(n):
    return lambda P, c: (max(np.nanmax(p[:, 1]) for p in P[-n:]), min(np.nanmin(p[:, 2]) for p in P[-n:]), 1, False)


def today(w):           # today's first w minutes; touched after that
    return lambda P, c: (np.nanmax(c[:w, 1]), np.nanmin(c[:w, 2]), w, True)


LEVELS = {
    "yesterday, full day (A4 V6 as built)": win(0, 375),
    "yesterday from 10:15": win(60, 375),
    "yesterday from 11:26 (the 23 Dec accident)": win(131, 375),
    "yesterday from 12:15": win(180, 375),
    "yesterday from 13:15": win(240, 375),
    "yesterday from 14:15": win(300, 375),
    "yesterday last 45 min": win(330, 375),
    "yesterday first 15 min": win(0, 15),
    "yesterday first 30 min": win(0, 30),
    "yesterday first 60 min": win(0, 60),
    "yesterday until 11:26": win(0, 131),
    "yesterday 10:15-14:15 (middle)": win(60, 300),
    "last 2 days": ndays(2),
    "last 3 days": ndays(3),
    "last 5 days": ndays(5),
    "today first 15 min": today(15),
    "today first 30 min": today(30),
    "today first 60 min": today(60),
    "today until 11:26": today(131),
}


def prepare():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    C = nifty()
    days = [x for x in ALL if x[:4] in ("2025", "2026") and x in C]
    F = {x: ffill(C[x]) for x in days}
    out = []
    for i in range(5, len(days)):
        b = days[i]
        c = F[b]
        P = [F[x] for x in days[i - 5:i]]
        if np.isnan(c[0, 3]) or any(np.isnan(p[:, 1]).all() for p in P):
            continue
        try:
            z = day(b)
        except Exception:
            continue
        lvs = {}
        for name, fn in LEVELS.items():
            hi, lo, start, forced = fn(P, c)
            lv = []
            for nm, lvl in (("PDH", hi), ("PDL", lo)):
                if forced:
                    side = "below" if nm == "PDH" else "above"
                else:
                    side = "below" if c[0, 3] < lvl else "above"
                t = next((m for m in range(start, 345) if (side == "below" and c[m, 1] >= lvl) or (side == "above" and c[m, 2] <= lvl)), None)
                if t is None:
                    continue
                r = ranks(z, t - 1, side, lvl)
                if r is None:
                    continue
                lv.append(dict(name=nm, lvl=float(lvl), side=side, t=t, rank=r))
            lvs[name] = lv
        out.append(dict(day=b, c=c.astype("f4"), exp=z.dte == 0, K=z.K, O=z.O.astype("f4"), Cl=z.C.astype("f4"), lvs=lvs))
    pickle.dump(out, open(CACHE, "wb"))
    return out


def stats(tr, year):
    xs = [t for t in tr if t[0][:4] == year]
    if not xs:
        return dict(n=0, won=0, net=0, wo5=0, mpos=0, mn=0, t=0)
    nets = np.array([t[1] for t in xs])
    byd, bym = defaultdict(float), defaultdict(float)
    for t in xs:
        byd[t[0]] += t[1]; bym[t[0][:7]] += t[1]
    v = np.array(sorted(byd.values()))
    tt = v.mean() / v.std(ddof=1) * len(v) ** .5 if len(v) > 2 else 0
    return dict(n=len(xs), won=float(np.mean(nets > 0)), net=float(nets.sum()), wo5=float(v[:-5].sum()),
                mpos=sum(x > 0 for x in bym.values()), mn=len(bym), t=float(tt))


RULES = {"V6 (wall bounce / no wall break)": "usual", "A4 (wall break / no wall bounce)": "reverse",
         "always bounce": "bounce", "always break": "break"}


def main():
    D = prepare()
    print(f"{len(D)} days, 10 lots, after charges. w/o5 = net without the 5 best days; mo+ = months up; t = t-value of the daily result\n")
    rows = []
    for rname, rule in RULES.items():
        print(rname)
        print(f"  {'level':44} | {'n':>4} {'won':>4} {'2025 net':>9} {'w/o5':>9} {'mo+':>5} {'t':>5} | {'n':>4} {'won':>4} {'2026 net':>9} {'w/o5':>9} {'mo+':>5} {'t':>5}")
        for lname in LEVELS:
            tr = sim([dict(d, lv=d["lvs"][lname]) for d in D], dict(BASE, rule=rule))
            a, b = stats(tr, "2025"), stats(tr, "2026")
            rows.append((rname, lname, a, b, tr))
            print(f"  {lname:44} | {a['n']:4} {a['won']:4.0%} {a['net']:9.0f} {a['wo5']:9.0f} {a['mpos']:2}/{a['mn']:<2} {a['t']:5.2f} | "
                  f"{b['n']:4} {b['won']:4.0%} {b['net']:9.0f} {b['wo5']:9.0f} {b['mpos']:2}/{b['mn']:<2} {b['t']:5.2f}")
        print()
    pickle.dump([(r, l, a, b, [(t[0], t[1], t[2], t[3], t[4]) for t in tr]) for r, l, a, b, tr in rows], open(os.path.join(HERE, "results.pkl"), "wb"))
    both = [(r, l, a, b) for r, l, a, b, _ in rows if a["net"] > 0 and b["net"] > 0]
    print(f"{len(rows)} versions; up in both years: {len(both)}; up in both years without the best 5 days: "
          f"{sum(a['wo5'] > 0 and b['wo5'] > 0 for _, _, a, b in both)}")
    for r, l, a, b in sorted(both, key=lambda x: -x[2]["net"]):
        print(f"  {r} | {l}: 2025 {a['net']:.0f} (w/o5 {a['wo5']:.0f}), 2026 {b['net']:.0f} (w/o5 {b['wo5']:.0f})")
    top = sorted(rows, key=lambda x: -x[2]["net"])[:10]
    print("\nBest 10 on 2025, and what they did in 2026")
    for r, l, a, b, _ in top:
        print(f"  {r} | {l}: 2025 {a['net']:.0f}, 2026 {b['net']:.0f}")
    r25 = np.array([x[2]["net"] for x in rows]); r26 = np.array([x[3]["net"] for x in rows])
    print(f"\n2025 result vs 2026 result across the {len(rows)} versions: correlation {np.corrcoef(r25, r26)[0, 1]:.2f}")


if __name__ == "__main__":
    main()
