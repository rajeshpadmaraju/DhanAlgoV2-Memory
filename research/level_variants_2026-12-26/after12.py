"""A7 with 12:00 in place of 11:26 (27 Dec 2026, the user: "after 12PM: do backtest"). Two readings:
  LEVEL  yesterday's high / low counted from 12:00 (A7: from 11:26)
  TRADE  A7 as built, but only touches from 12:00 today
Rest as A7: always bounce, 1-minute close 10 points back within 5 minutes, sold after 60 minutes.
Dhan 1-minute candles + option history, 2022-2026 (to 24 Dec), 10 lots, after charges."""
import os, sys, csv, gzip, pickle, datetime as dt
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import entries_exits as ee
from levels import ffill, ALL, day, ranks, stats, win
N = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/nifty"
LV = {"from 11:26 (A7 as built)": win(131, 375), "from 12:00": win(165, 375), "from 12:30": win(195, 375), "from 13:00": win(225, 375),
      "full day": win(0, 375)}
CACHE = os.path.join(HERE, "days_after12.pkl")
YEARS = ("2022", "2023", "2024", "2025", "2026")


def prepare():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    C = defaultdict(lambda: np.full((375, 4), np.nan))
    for y in YEARS:
        for r in csv.DictReader(gzip.open(f"{N}/nifty-1m-{y}.csv.gz", "rt")):
            t = dt.datetime.fromtimestamp(int(r["ts"]), dt.timezone.utc); m = t.hour * 60 + t.minute - 555
            if 0 <= m < 375:
                C[t.date().isoformat()][m] = [float(r[c]) for c in ("open", "high", "low", "close")]
    days = [x for x in ALL if x[:4] in YEARS and x in C]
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
                if t is not None:
                    lv.append(dict(name=nm, lvl=float(lvl), side=side, t=t, rank=ranks(z, t - 1, side, lvl) or {25: 99, 50: 99, 100: 99}))
            L[name] = lv
        out.append(dict(day=b, c=c.astype("f4"), exp=z.dte == 0, K=z.K, O=z.O.astype("f4"), Cl=z.C.astype("f4"), L=L, ema=np.zeros(375)))
    pickle.dump(out, open(CACHE, "wb"))
    return out


def trades(lv):
    keep = []; orig = ee.stats
    ee.stats = lambda tr, y: keep.append(tr) or {}
    ee.run((lv, "always bounce", "close 10 pts past, 5 min", "hold 60")); ee.stats = orig
    return keep[0]


def show(label, tr):
    byd = defaultdict(float)
    for d_, n in tr:
        byd[d_] += n
    for y in YEARS:
        a = stats(tr, y)
        print(f"  {label:34} {y} {a['n']:4} {a['won']:4.0%} {a['net']:9.0f} {a['wo5']:9.0f} {a['mpos']:2}/{a['mn']:<2} {a['t']:5.2f}")
    for nm, ys in (("2022-2024", YEARS[:3]), ("2025-2026", YEARS[3:]), ("all 5 years", YEARS)):
        v = np.array([n for d_, n in byd.items() if d_[:4] in ys])
        print(f"  {label:34} {nm:11} {v.sum():9.0f}  t {v.mean() / v.std(ddof=1) * len(v) ** .5:5.2f}")
    print()


if __name__ == "__main__":
    full = prepare()
    print(f"{len(full)} days. n, won, net, net without the 5 best days, months up, t\n")
    print("LEVEL: yesterday's high / low counted from ...")
    ee.D = full
    for lv in LV:
        show(lv, trades(lv))
    print("TRADE: only touches from 12:00 today")
    for lv in ("from 11:26 (A7 as built)", "from 12:00", "full day"):
        ee.D = [dict(d, L={k: [x for x in v if x["t"] >= 165] for k, v in d["L"].items()}) for d in full]
        show(lv + ", touch after 12:00", trades(lv))
    print("TRADE: only touches before 12:00 today")
    ee.D = [dict(d, L={k: [x for x in v if x["t"] < 165] for k, v in d["L"].items()}) for d in full]
    show("from 11:26, touch before 12:00", trades("from 11:26 (A7 as built)"))
