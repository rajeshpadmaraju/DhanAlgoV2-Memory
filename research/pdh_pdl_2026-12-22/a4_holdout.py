"""Unseen check of the A4 versions on 2022-2024 (the user asked, 22 Dec 2026).

The lead chosen on 2025-2026 (a4_versions.py) is fixed before looking: A4 with the wall within 25 points
of the level (not 50). Shown beside A4 as built, and confirm-within-5-min (the other small gain).

NIFTY for 2022-2024: Dhan's exact candles are not stored for those years (the download is refused in
market hours), so NIFTY minutes come from the option history's spot column (the close of each minute;
open = the close before; high/low = the larger/smaller of the two). That misses spikes inside a minute
(and 09:15 highs). Calibration: 2025 and 2026 run both ways, Dhan candles vs the spot column.
Everything else as a4_versions.py (10 lots, slippage, charges, day stop, expiry afternoon, one per level).
"""
import os, sys, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a4_versions import ranks, sim, BASE, prepare, period  # noqa: E402
from bench import ALL, day  # noqa: E402

CACHE = os.path.join(HERE, "a4_days_spot.pkl")
DCACHE = os.path.join(HERE, "a4_days_dhan_2022_2024.pkl")
NDIR = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/nifty"


def dhan_candles(years):
    """Dhan's exact 1-minute NIFTY candles for the given years (None if a year's file is missing)."""
    import csv, gzip, datetime as dt
    from collections import defaultdict
    out = defaultdict(lambda: np.full((375, 4), np.nan))
    for y in years:
        f = f"{NDIR}/nifty-1m-{y}.csv.gz"
        if not os.path.exists(f):
            return None
        with gzip.open(f, "rt") as fh:
            for r in csv.DictReader(fh):
                if r.get("src", "dhan") != "dhan":
                    continue
                t = dt.datetime.utcfromtimestamp(int(r["ts"]))  # ts is already IST
                m = t.hour * 60 + t.minute - 555
                if 0 <= m < 375:
                    out[t.date().isoformat()][m] = [float(r[c]) for c in ("open", "high", "low", "close")]
    return out


def prepare_dhan():
    """2022-2024 days with Dhan's candles for NIFTY (levels, touches, confirmations)."""
    if os.path.exists(DCACHE):
        return pickle.load(open(DCACHE, "rb"))
    from history import ffill
    C = dhan_candles((2021, 2022, 2023, 2024)) or dhan_candles((2022, 2023, 2024))
    if C is None:
        return None
    days = [x for x in ALL if x[:4] in ("2022", "2023", "2024") and x in C]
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
        out.append(dict(day=b, c=c.astype("f4"), exp=z.dte == 0, K=z.K, O=z.O.astype("f4"), Cl=z.C.astype("f4"), lv=lv))
    pickle.dump(out, open(DCACHE, "wb"))
    return out


def spot_candles(z):
    s = z.s.astype("f8")
    c = np.full((375, 4), np.nan)
    c[:, 3] = s
    c[1:, 0] = s[:-1]
    c[0, 0] = s[0]
    c[:, 1] = np.maximum(c[:, 0], c[:, 3])
    c[:, 2] = np.minimum(c[:, 0], c[:, 3])
    return c


def prepare_spot():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    days = [x for x in ALL if x[:4] in ("2022", "2023", "2024", "2025", "2026")]
    out, prev = [], None
    for b in days:
        try:
            z = day(b)
        except Exception:
            prev = None; continue
        if z.n < 300:
            prev = None; continue
        c = spot_candles(z)
        if prev is None:
            prev = c; continue
        p, prev = prev, c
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
        out.append(dict(day=b, c=c.astype("f4"), exp=z.dte == 0, K=z.K, O=z.O.astype("f4"), Cl=z.C.astype("f4"), lv=lv))
    pickle.dump(out, open(CACHE, "wb"))
    return out


VERSIONS = [("A4 as built (wall within 50)", BASE),
            ("LEAD: wall within 25", dict(BASE, near=25)),
            ("confirm within 5 min", dict(BASE, win=5)),
            ("wall 25 + confirm 5 min", dict(BASE, near=25, win=5)),
            ("control: opposite rule", dict(BASE, rule="usual")),
            ("control: always bounce", dict(BASE, rule="bounce")),
            ("control: always break", dict(BASE, rule="break"))]


def stats(tr, year):
    from collections import defaultdict
    xs = [t for t in tr if t[0][:4] == year and (year != "2026" or t[0] < "2026-12-01")]
    if not xs:
        return None
    nets = np.array([t[1] for t in xs])
    byday, bymo = defaultdict(float), defaultdict(float)
    for t in xs:
        byday[t[0]] += t[1]; bymo[t[0][:7]] += t[1]
    v = sorted(byday.values())
    eq = np.cumsum([byday[d] for d in sorted(byday)])
    dd = float(np.max(np.maximum.accumulate(np.concatenate([[0], eq]))[1:] - eq))
    return dict(n=len(xs), won=np.mean(nets > 0), net=nets.sum(), wo5=sum(v[:-5]), mpos=sum(x > 0 for x in bymo.values()),
                mn=len(bymo), dd=dd)


def show(label, s):
    if s is None:
        return f"  {label:30} -"
    return (f"  {label:30} {s['n']:4} {s['won']:4.0%} {s['net']:10.0f} {s['wo5']:10.0f} {s['mpos']:3}/{s['mn']:<3} {s['dd']:9.0f}")


def main():
    S = S_spot = prepare_spot()
    if "--dhan" in sys.argv:
        S = prepare_dhan()
        if S is None:
            sys.exit("Dhan candles for 2022-2024 are not in " + NDIR)
        print("NIFTY 2022-2024 from DHAN'S EXACT 1-minute candles")
    D = prepare()
    head = f"  {'':30} {'n':>4} {'won':>4} {'net':>10} {'w/o best5':>10} {'mo+':>7} {'drawdown':>9}"
    print("10 lots, after charges. w/o best5 = net without the 5 best days; mo+ = months positive\n")
    if "--dhan" in sys.argv:
        print("CHECK: 2022-2024, Dhan candles vs the spot column (how far the void run was off)")
        a_src, b_src, yrs = S, S_spot, ("2022", "2023", "2024")
    else:
        print("CALIBRATION: same years, Dhan candles vs the spot column (2026 = Jan-Nov)")
        a_src, b_src, yrs = D, S, ("2025", "2026")
    for label, P in VERSIONS[:4]:
        a, b = sim(a_src, P), sim(b_src, P)
        for y in yrs:
            sa, sb = stats(a, y), stats(b, y)
            print(f"  {label:30} {y}  Dhan {sa['n']:4} {sa['net']:10.0f}   spot {sb['n']:4} {sb['net']:10.0f}")
    da = {(t[0]) for t in sim(D, BASE)}
    print()
    for y in ("2022", "2023", "2024"):
        print(f"{y} (unseen)")
        print(head)
        for label, P in VERSIONS:
            print(show(label, stats(sim(S, P), y)))
        print()
    print("2022-2024 together")
    print(head)
    from collections import defaultdict
    for label, P in VERSIONS:
        tr = [t for t in sim(S, P) if t[0][:4] in ("2022", "2023", "2024")]
        nets = np.array([t[1] for t in tr])
        byday, bymo = defaultdict(float), defaultdict(float)
        for t in tr:
            byday[t[0]] += t[1]; bymo[t[0][:7]] += t[1]
        v = sorted(byday.values())
        eq = np.cumsum([byday[d] for d in sorted(byday)])
        dd = float(np.max(np.maximum.accumulate(np.concatenate([[0], eq]))[1:] - eq))
        print(f"  {label:30} {len(tr):4} {np.mean(nets > 0):4.0%} {nets.sum():10.0f} {sum(v[:-5]):10.0f} "
              f"{sum(x > 0 for x in bymo.values()):3}/{len(bymo):<3} {dd:9.0f}")
    lead = [t for t in sim(S, dict(BASE, near=25)) if t[0][:4] in ("2022", "2023", "2024")]
    pickle.dump(lead, open(os.path.join(HERE, "a4_holdout_lead_trades.pkl"), "wb"))
    print("\nLEAD by month, 2022-2024")
    bymo = defaultdict(lambda: [0, 0.0])
    for t in lead:
        bymo[t[0][:7]][0] += 1; bymo[t[0][:7]][1] += t[1]
    run = 0
    for m in sorted(bymo):
        run += bymo[m][1]
        print(f"  {m} {bymo[m][0]:3} {bymo[m][1]:9.0f} {run:10.0f}")


if __name__ == "__main__":
    main()
