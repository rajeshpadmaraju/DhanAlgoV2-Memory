"""The one group that was up in both 2025 and 2026 without its best 5 days, on 2022-2024 (never seen).
Frozen before the run: yesterday's high/low measured from 11:26, always bounce, entry on a 1-minute close
10 points back from the level within 15 minutes of the touch; exits hold 60, premium -20/+40, premium -25/+25.
Shown beside it: the same entry and exits on yesterday's full-day high/low.
"""
import os, sys, csv, gzip, pickle, datetime as dt
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import entries_exits as ee
from levels import ffill, ALL, day, ranks, stats, win

N = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/nifty"
LV = {"yesterday high/low from 11:26": win(131, 375), "yesterday high/low": win(0, 375)}
CACHE = os.path.join(HERE, "days_2022_2024.pkl")


def prepare():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    C = defaultdict(lambda: np.full((375, 4), np.nan))
    for y in (2022, 2023, 2024):
        for r in csv.DictReader(gzip.open(f"{N}/nifty-1m-{y}.csv.gz", "rt")):
            t = dt.datetime.fromtimestamp(int(r["ts"]), dt.timezone.utc); m = t.hour * 60 + t.minute - 555
            if 0 <= m < 375:
                C[t.date().isoformat()][m] = [float(r[c]) for c in ("open", "high", "low", "close")]
    days = [x for x in ALL if x[:4] in ("2022", "2023", "2024") and x in C]
    out = []
    for a, b in zip(days, days[1:]):
        p, c = ffill(C[a]), ffill(C[b])
        if np.isnan(c[0, 3]) or np.isnan(p[:, 1]).any():
            continue
        try:
            z = day(b)
        except Exception:
            continue
        L = {}
        for name, fn in LV.items():
            hi, lo, _, _ = fn([p], c); lv = []
            for nm, lvl in (("PDH", hi), ("PDL", lo)):
                side = "below" if c[0, 3] < lvl else "above"
                t = next((m for m in range(1, 345) if (side == "below" and c[m, 1] >= lvl) or (side == "above" and c[m, 2] <= lvl)), None)
                if t is None:
                    continue
                r = ranks(z, t - 1, side, lvl) or {25: 99, 50: 99, 100: 99}
                lv.append(dict(name=nm, lvl=float(lvl), side=side, t=t, rank=r))
            L[name] = lv
        cc = c[:, 3].astype(float); e = np.empty(375); e[0] = cc[0]
        for m in range(1, 375):
            e[m] = e[m - 1] + (cc[m] - e[m - 1]) * 2 / 21
        out.append(dict(day=b, c=c.astype("f4"), exp=z.dte == 0, K=z.K, O=z.O.astype("f4"), Cl=z.C.astype("f4"), L=L, ema=e))
    pickle.dump(out, open(CACHE, "wb"))
    return out


def trades(P):
    """ee.run, keeping the trades"""
    keep = []
    orig = ee.stats
    ee.stats = lambda tr, y: keep.append(tr) or {}
    ee.run(P); ee.stats = orig
    return keep[0]


if __name__ == "__main__":
    ee.D = prepare()
    print(f"{len(ee.D)} days 2022-2024, 10 lots (650), after charges\n")
    print(f"  {'level':30} {'exit':22} | " + " | ".join(f"{y}: n  won      net     w/o5     t" for y in ("2022", "2023", "2024")) + " | 3 years")
    for lv, en in [(l, e) for l in LV for e in ("close 10 pts past, 5 min", "close 10 pts past, 15 min")]:
        print(f"  entry: {en}")
        for x in ("hold 60", "premium -20% / +40%", "premium -25% / +25%"):
            tr = trades((lv, "always bounce", en, x))
            s = [stats(tr, y) for y in ("2022", "2023", "2024")]
            byd = defaultdict(float)
            for d_, n in tr:
                byd[d_] += n
            v = np.array(list(byd.values()))
            print(f"  {lv:30} {x:22} | " + " | ".join(f"{a['n']:7} {a['won']:4.0%} {a['net']:8.0f} {a['wo5']:8.0f} {a['t']:5.2f}" for a in s)
                  + f" | {v.sum():9.0f}  t {v.mean() / v.std(ddof=1) * len(v) ** .5:5.2f}")
