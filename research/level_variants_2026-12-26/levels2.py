"""A4 V6 on levels from PRICE MOVEMENT and LIQUIDITY, and their combinations (26 Dec 2026).
The user: "not timing .. based on levels movement and liquidity combinations check it".

Each definition gives candidate prices known before 09:16. Resistance = the nearest candidate at
least 5 points above NIFTY's 09:15 close, support = the nearest at least 5 points below; the first
touch of each is traded as A4 V6 does (a4_versions.sim; only the level changes).
Prices: Dhan's 1-minute NIFTY candles. Liquidity: Dhan option history (OI and volume per strike).
Chosen on 2025, checked on 2026 (to 24 Dec).
"""
import os, sys, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from levels import nifty, ffill, ALL, day, ranks, sim, BASE, stats, RULES  # noqa: E402

CACHE = os.path.join(HERE, "days2.pkl")
GAP = 5


def swings(p, n):
    """turning points of a day: a minute whose high (low) is the extreme of n minutes either side"""
    out = []
    for m in range(n, 375 - n):
        if p[m, 1] >= np.nanmax(p[m - n:m + n + 1, 1]):
            out.append(float(p[m, 1]))
        if p[m, 2] <= np.nanmin(p[m - n:m + n + 1, 2]):
            out.append(float(p[m, 2]))
    return out


def clusters(pts, width, need):
    pts = sorted(pts); out = []; i = 0
    while i < len(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1] - pts[i] <= width:
            j += 1
        if j - i + 1 >= need:
            out.append(float(np.mean(pts[i:j + 1])))
        i = j + 1
    return out


def last_oi(z):
    """OI per strike at the close: the last value of the final 30 minutes; [strikes, 2]"""
    a = z.OI[345:375]
    out = np.zeros(a.shape[1:])
    for m in range(a.shape[0]):
        out = np.where(np.isnan(a[m]), out, a[m])
    return out


def profile(p, z, bin_=10):
    """option volume traded at each NIFTY price (10-point bins) -> (POC, VAH, VAL, high-volume nodes)"""
    px, v = p[:, 3], np.nan_to_num(z.vol)
    if v.sum() <= 0:
        return None
    b = np.floor(px / bin_).astype(int); lo = b.min()
    h = np.bincount(b - lo, weights=v)
    poc = int(h.argmax()); a = c = poc; tot = h[poc]
    while tot < .7 * h.sum():
        up = h[c + 1] if c + 1 < len(h) else -1; dn = h[a - 1] if a > 0 else -1
        if up >= dn:
            c += 1; tot += up
        else:
            a -= 1; tot += dn
    mid = lambda i: (i + lo + .5) * bin_
    sm = np.convolve(h, [.25, .5, .25], "same")
    hvn = [mid(i) for i in range(1, len(sm) - 1) if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] >= .5 * sm.max()]
    return mid(poc), mid(c), mid(a), hvn


def near(xs, ys, d):
    return [x for x in xs if any(abs(x - y) <= d for y in ys)]


def candidates(P, Z, ref):
    """name -> candidate prices. P: candles of the last 3 days (latest last), Z: their option days."""
    p, z = P[-1], Z[-1]
    H, L, C = float(np.nanmax(p[:, 1])), float(np.nanmin(p[:, 2])), float(p[-1, 3])
    K = np.array(z.K, float); oi = last_oi(z); vol = np.nansum(z.V, axis=0)
    ce = [k for k in K[np.argsort(-oi[:, 0])] if k > ref][:3]            # biggest call OI above
    pe = [k for k in K[np.argsort(-oi[:, 1])] if k < ref][:3]            # biggest put OI below
    vt = vol.sum(axis=1); vtop = list(K[np.argsort(-vt)][:4])
    prof = profile(p, z)
    poc, vah, val, hvn = prof if prof else (None, None, None, [])
    s15, s30 = swings(p, 15), swings(p, 30)
    s3 = [x for q in P for x in swings(q, 15)]
    piv = (H + L + C) / 3
    walls = ce[:1] + pe[:1]; walls3 = ce + pe
    out = {
        "yesterday high/low (A4 V6 as built)": [H, L],
        "MOVE turning points, yesterday (15 min)": s15,
        "MOVE turning points, yesterday (30 min)": s30,
        "MOVE turning points, 3 days": s3,
        "MOVE price turned 3+ times, 3 days": clusters(s3, 15, 3),
        "MOVE price turned 2+ times, yesterday": clusters(s15, 15, 2),
        "MOVE pivot points (P, R1, S1, R2, S2)": [piv, 2 * piv - L, 2 * piv - H, piv + H - L, piv - H + L],
        "MOVE yesterday close": [C],
        "LIQ biggest OI strike each side": walls,
        "LIQ 3 biggest OI strikes each side": walls3,
        "LIQ most traded strikes (top 4)": vtop,
        "LIQ volume area (POC, VAH, VAL)": [x for x in (poc, vah, val) if x],
        "LIQ volume area edges (VAH, VAL)": [x for x in (vah, val) if x],
        "LIQ high-volume prices": hvn,
        "LIQ round 100s": [np.floor(ref / 100) * 100, np.ceil(ref / 100) * 100, np.floor(ref / 100) * 100 - 100, np.ceil(ref / 100) * 100 + 100],
        "BOTH high/low at a big OI strike (25 pts)": near([H, L], walls3, 25),
        "BOTH high/low away from big OI (25 pts)": [x for x in (H, L) if x not in near([H, L], walls3, 25)],
        "BOTH turning point at a big OI strike": near(s3, walls3, 25),
        "BOTH turning point at the biggest OI strike": near(s3, walls, 25),
        "BOTH turning point at a high-volume price": near(s3, hvn + ([poc] if poc else []), 15),
        "BOTH turning point at volume area edge": near(s3, [x for x in (vah, val) if x], 15),
        "BOTH big OI strike that is also most traded": [k for k in walls3 if k in vtop],
        "BOTH big OI strike at a turning point": near(walls3, s3, 25),
        "BOTH turned 2+ times at a big OI strike": near(clusters(s3, 15, 2), walls3, 25),
        "BOTH high/low at a high-volume price": near([H, L], hvn + [x for x in (vah, val) if x], 15),
        "ALL turning point + big OI + high volume": near(near(s3, walls3, 25), hvn + [x for x in (poc, vah, val) if x], 20),
    }
    return out


def prepare():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    C = nifty()
    days = [x for x in ALL if x[:4] in ("2025", "2026") and x in C]
    F = {x: ffill(C[x]) for x in days}
    out = []
    for i in range(5, len(days)):
        b = days[i]; c = F[b]
        P = [F[x] for x in days[i - 3:i]]
        if np.isnan(c[0, 3]) or any(np.isnan(p[:, 1]).any() for p in P):
            continue
        try:
            z = day(b); Z = [day(x) for x in days[i - 3:i]]
        except Exception:
            continue
        ref = float(c[0, 3]); lvs = {}
        for name, cand in candidates(P, Z, ref).items():
            up = [x for x in cand if x >= ref + GAP]; dn = [x for x in cand if x <= ref - GAP]
            lv = []
            for nm, lvl, side in (("PDH", min(up) if up else None, "below"), ("PDL", max(dn) if dn else None, "above")):
                if lvl is None:
                    continue
                t = next((m for m in range(1, 345) if (side == "below" and c[m, 1] >= lvl) or (side == "above" and c[m, 2] <= lvl)), None)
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


def main():
    D = prepare()
    names = list(D[0]["lvs"])
    print(f"{len(D)} days, 10 lots, after charges. w/o5 = net without the 5 best days; mo+ = months up; t = t-value of the daily result\n")
    rows = []
    for rname, rule in RULES.items():
        print(rname)
        print(f"  {'level':46} | {'n':>4} {'won':>4} {'2025 net':>9} {'w/o5':>9} {'mo+':>5} {'t':>5} | {'n':>4} {'won':>4} {'2026 net':>9} {'w/o5':>9} {'mo+':>5} {'t':>5}")
        for lname in names:
            tr = sim([dict(d, lv=d["lvs"][lname]) for d in D], dict(BASE, rule=rule))
            a, b = stats(tr, "2025"), stats(tr, "2026")
            rows.append((rname, lname, a, b))
            print(f"  {lname:46} | {a['n']:4} {a['won']:4.0%} {a['net']:9.0f} {a['wo5']:9.0f} {a['mpos']:2}/{a['mn']:<2} {a['t']:5.2f} | "
                  f"{b['n']:4} {b['won']:4.0%} {b['net']:9.0f} {b['wo5']:9.0f} {b['mpos']:2}/{b['mn']:<2} {b['t']:5.2f}")
        print()
    both = [x for x in rows if x[2]["net"] > 0 and x[3]["net"] > 0]
    print(f"{len(rows)} versions; up in both years: {len(both)}; also up in both without the best 5 days: "
          f"{sum(a['wo5'] > 0 and b['wo5'] > 0 for _, _, a, b in both)}; t above 2 in both years: {sum(a['t'] > 2 and b['t'] > 2 for _, _, a, b in rows)}")
    for r, l, a, b in sorted(both, key=lambda x: -x[2]["net"]):
        print(f"  {r} | {l}: 2025 {a['net']:.0f} (w/o5 {a['wo5']:.0f}, n {a['n']}, t {a['t']:.2f}), 2026 {b['net']:.0f} (w/o5 {b['wo5']:.0f}, n {b['n']}, t {b['t']:.2f})")
    print("\nBest 10 on 2025, and what they did in 2026")
    for r, l, a, b in sorted(rows, key=lambda x: -x[2]["net"])[:10]:
        print(f"  {r} | {l}: 2025 {a['net']:.0f}, 2026 {b['net']:.0f}")
    r25 = np.array([x[2]["net"] for x in rows]); r26 = np.array([x[3]["net"] for x in rows])
    print(f"\n2025 result vs 2026 result across the {len(rows)} versions: correlation {np.corrcoef(r25, r26)[0, 1]:.2f}")


if __name__ == "__main__":
    main()
