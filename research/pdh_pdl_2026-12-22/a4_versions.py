"""Versions of A4 (confirmed entry after the touch of yesterday's high/low) on the 1-minute history.

Base = A4 as built (a_strategies.py): reverse wall rule (top-3 OI strike on that side within 50 pts
-> break, else bounce), entry after the first 1-minute close on the expected side within 15 min,
ATM, sell after 60 min or 15:15. One trade per level per day, no entry from 13:00 on expiry day,
day stop Rs 1,000/lot, 10 lots, 0.5% slippage each side, Dhan charges.

Method: one setting changed at a time from the base, then a grid. The grid is ranked on 2025 only
(training); 2026 Jan-Nov is the check it never saw. 2026 Dec 1-15 is shown but not used.
"""
import os, sys, pickle, itertools
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from history import nifty, ffill, END  # noqa: E402
from bench import ALL, day, charges  # noqa: E402

LOTS = 10
QTY, SLIP, DAY_STOP = LOTS * 65, 0.005, 1000 * LOTS
EXPIRY_BLOCK, LAST_ENTRY = 225, 345
NEARS = (25, 50, 100)
CACHE = os.path.join(HERE, "a4_days.pkl")


def ranks(z, t, side, lvl):
    col = 0 if side == "below" else 1
    s = z.s[t]
    oi = {k: z.OI[t, i, col] for i, k in enumerate(z.K)
          if not np.isnan(z.OI[t, i, col]) and z.OI[t, i, col] > 0 and ((col == 0 and k > s) or (col == 1 and k < s))}
    if not oi:
        return None
    order = sorted(oi, key=lambda k: -oi[k])
    out = {}
    for nr in NEARS:
        near = [k for k in oi if abs(k - lvl) <= nr]
        out[nr] = min(order.index(k) for k in near) + 1 if near else 99
    return out


def prepare():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    C = nifty()
    days = [x for x in ALL if x[:4] in ("2025", "2026") and x in C]
    out = []
    for a, b in zip(days, days[1:]):
        p, c = ffill(C[a]), ffill(C[b])
        if np.isnan(p[:, 1]).all() or np.isnan(c[0, 3]):
            continue
        try:
            z = day(b)
        except Exception:
            continue
        lv = []
        for name, lvl in (("PDH", np.nanmax(p[:, 1])), ("PDL", np.nanmin(p[:, 2]))):
            side = "below" if c[0, 3] < lvl else "above"
            t = next((m for m in range(1, 345) if (side == "below" and c[m, 1] >= lvl) or (side == "above" and c[m, 2] <= lvl)), None)
            if t is None:
                continue
            r = ranks(z, t - 1, side, lvl)
            if r is None:
                continue
            lv.append(dict(name=name, lvl=lvl, side=side, t=t, rank=r))
        out.append(dict(day=b, c=c.astype("f4"), exp=z.dte == 0, K=z.K, O=z.O[:, :, :].astype("f4"), Cl=z.C.astype("f4"), lv=lv))
    pickle.dump(out, open(CACHE, "wb"))
    return out


def price(d, k, typ, m, field):
    i = np.searchsorted(d["K"], k)
    if i >= len(d["K"]) or d["K"][i] != k:
        return np.nan
    side = 0 if typ == "CE" else 1
    for q in range(m, max(m - 5, -1), -1):
        v = (d["O"] if (field == "open" and q == m) else d["Cl"])[q, i, side]
        if not np.isnan(v):
            return float(v)
    return np.nan


BASE = dict(rule="reverse", top=3, near=50, win=15, buf=0, hold=60, stop=None, tgt=None, frm=1, until=344, itm=0)


def sim(D, P):
    trades = []
    for d in D:
        c = d["c"]
        cands = []
        for L in d["lv"]:
            t = L["t"]
            if not (P["frm"] <= t <= P["until"]):
                continue
            sgn = 1 if L["side"] == "below" else -1
            wall = L["rank"][P["near"]] <= P["top"]
            want = {"reverse": "BREAK" if wall else "BOUNCE", "usual": "BOUNCE" if wall else "BREAK",
                    "break": "BREAK", "bounce": "BOUNCE", "first": None}[P["rule"]]
            if P["win"] == 0:
                q, kind = t, want
            else:
                q = kind = None
                for m in range(t, min(t + P["win"], 375)):
                    thru = (c[m, 3] - L["lvl"]) * sgn
                    if want in ("BREAK", None) and thru >= P["buf"]:
                        q, kind = m, "BREAK"; break
                    if want in ("BOUNCE", None) and thru <= -P["buf"]:
                        q, kind = m, "BOUNCE"; break
                if q is None:
                    continue
            e = q + 1
            if e > LAST_ENTRY:
                continue
            typ = "CE" if (sgn > 0) == (kind == "BREAK") else "PE"
            k = round(c[q, 3] / 50) * 50 + (-50 if typ == "CE" else 50) * P["itm"]
            cands.append((e, L["name"], typ, k, kind, wall))
        done = []
        for e, name, typ, k, kind, wall in sorted(cands):
            if d["exp"] and e >= EXPIRY_BLOCK:
                continue
            if sum(n for x, n in done if x <= e) <= -DAY_STOP:
                continue
            p_in = price(d, k, typ, e, "open")
            if np.isnan(p_in) or p_in < 5:
                continue
            x = END if P["hold"] == "1515" else min(e + P["hold"], END)
            if P["stop"] or P["tgt"]:
                n0, s = c[e, 0], (1 if typ == "CE" else -1)
                for q in range(e, x):
                    mv = (c[q, 3] - n0) * s
                    if (P["stop"] and mv <= -P["stop"]) or (P["tgt"] and mv >= P["tgt"]):
                        x = q + 1; break
            p_out = price(d, k, typ, min(x, 374), "open")
            if np.isnan(p_out):
                continue
            buy, sell = p_in * (1 + SLIP), max(0.05, p_out * (1 - SLIP))
            net = (sell - buy) * QTY - charges(buy * QTY, sell * QTY, 2)
            done.append((x, net))
            trades.append((d["day"], net, kind, wall, name, typ, k, e, x, p_in, p_out))
    return trades


def period(x):
    return "2025" if x < "2026-01-01" else ("2026" if x < "2026-12-01" else "Dec")


def summary(tr):
    out = {}
    for per in ("2025", "2026", "Dec"):
        xs = [t for t in tr if period(t[0]) == per]
        nets = np.array([t[1] for t in xs]) if xs else np.zeros(0)
        byday = defaultdict(float)
        for t in xs:
            byday[t[0]] += t[1]
        v = sorted(byday.values())
        bymo = defaultdict(float)
        for t in xs:
            bymo[t[0][:7]] += t[1]
        out[per] = dict(n=len(xs), won=float(np.mean(nets > 0)) if len(xs) else 0, net=float(nets.sum()),
                        wo5=float(sum(v[:-5])), mpos=sum(x > 0 for x in bymo.values()), mn=len(bymo))
    return out


def line(label, s):
    a, b, dc = s["2025"], s["2026"], s["Dec"]
    return (f"  {label:44} {a['n']:4} {a['won']:4.0%} {a['net']:9.0f} {a['wo5']:9.0f} {a['mpos']:2}/{a['mn']:<2} | "
            f"{b['n']:4} {b['won']:4.0%} {b['net']:9.0f} {b['wo5']:9.0f} {b['mpos']:2}/{b['mn']:<2} | {dc['n']:2} {dc['net']:8.0f}")


HEAD = (f"  {'version':44} {'n':>4} {'won':>4} {'2025 net':>9} {'w/o best5':>9} {'mo+':>5} | "
        f"{'n':>4} {'won':>4} {'2026 net':>9} {'w/o best5':>9} {'mo+':>5} | Dec 1-15")


def main():
    D = prepare()
    print(f"{len(D)} days; 10 lots, after charges. 2026 = Jan-Nov. 'w/o best5' = net without the 5 best days; mo+ = months positive\n")
    print("ONE CHANGE AT A TIME FROM A4 AS BUILT")
    print(HEAD)
    print(line("A4 as built", summary(sim(D, BASE))))
    singles = [
        ("rule", ["usual", "break", "bounce", "first"]),
        ("win", [0, 5, 10, 30]),
        ("buf", [5, 10, 20]),
        ("hold", [15, 30, 45, 90, "1515"]),
        ("stop", [15, 20, 30, 40]),
        ("tgt", [30, 50, 80]),
        ("top", [1, 2, 5]),
        ("near", [25, 100]),
        ("frm", [16, 46, 106]),       # touch from 09:31 / 10:01 / 11:01
        ("until", [105, 165, 225]),   # touch until 11:00 / 12:00 / 13:00
        ("itm", [1, -1]),
    ]
    for key, vals in singles:
        for v in vals:
            P = dict(BASE, **{key: v})
            print(line(f"{key} = {v}", summary(sim(D, P))))
        print()

    print("GRID (rule x confirm window x buffer x hold x NIFTY stop), ranked on 2025 only")
    grid = list(itertools.product(["reverse", "usual", "break", "bounce", "first"], [5, 10, 15, 30], [0, 5, 10, 20],
                                  [15, 30, 60, 90, "1515"], [None, 20, 30]))
    res = []
    for rule, win, buf, hold, stop in grid:
        P = dict(BASE, rule=rule, win=win, buf=buf, hold=hold, stop=stop)
        res.append((f"{rule} win{win} buf{buf} hold{hold} stop{stop}", summary(sim(D, P))))
    n = len(res)
    pos25 = sum(s["2025"]["net"] > 0 for _, s in res)
    pos26 = sum(s["2026"]["net"] > 0 for _, s in res)
    both = [(l, s) for l, s in res if s["2025"]["net"] > 0 and s["2026"]["net"] > 0]
    robust = [(l, s) for l, s in both if s["2025"]["wo5"] > 0 and s["2026"]["wo5"] > 0]
    print(f"  {n} versions: positive 2025 {pos25}, positive 2026 {pos26}, both {len(both)}, both even without the best 5 days {len(robust)}")
    print("\n  top 15 by 2025 net, and what they did in 2026 (never seen when ranking)")
    print(HEAD)
    for l, s in sorted(res, key=lambda r: -r[1]["2025"]["net"])[:15]:
        print(line(l, s))
    top25 = sorted(res, key=lambda r: -r[1]["2025"]["net"])[:50]
    print(f"\n  the 50 best on 2025: median 2026 net {np.median([s['2026']['net'] for _, s in top25]):.0f}, "
          f"positive in 2026 {sum(s['2026']['net'] > 0 for _, s in top25)}/50")
    rest = sorted(res, key=lambda r: -r[1]["2025"]["net"])[50:]
    print(f"  all the others:      median 2026 net {np.median([s['2026']['net'] for _, s in rest]):.0f}, "
          f"positive in 2026 {sum(s['2026']['net'] > 0 for _, s in rest)}/{len(rest)}")
    print("\n  positive in both years even without the best 5 days")
    print(HEAD)
    for l, s in sorted(robust, key=lambda r: -min(r[1]["2025"]["wo5"], r[1]["2026"]["wo5"]))[:25]:
        print(line(l, s))
    by_rule = defaultdict(list)
    for l, s in res:
        by_rule[l.split()[0]].append(s)
    print("\n  by rule: median net over its versions (2025 / 2026), share positive in both")
    for r, ss in by_rule.items():
        print(f"  {r:8} {np.median([s['2025']['net'] for s in ss]):9.0f} {np.median([s['2026']['net'] for s in ss]):9.0f}  "
              f"{np.mean([s['2025']['net'] > 0 and s['2026']['net'] > 0 for s in ss]):4.0%}")
    pickle.dump(res, open(os.path.join(HERE, "a4_versions_grid.pkl"), "wb"))


if __name__ == "__main__":
    main()
