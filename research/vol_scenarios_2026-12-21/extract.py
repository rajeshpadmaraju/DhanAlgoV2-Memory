"""Pass 1: for every day of the 1-minute option history, the features at each decision time and the outcome of every
candidate trade (650 qty, charges included, at 0.2% and 0.5% slippage per fill). No conditions here.
Decision at minute m uses data up to the close of m-1; the trade is done at the close of m."""
import gzip, csv, glob, os, pickle, sys, datetime as d
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
HIST = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/nifty_1m"
DAYS = [os.path.basename(f)[:10] for f in sorted(glob.glob(HIST + "/*.gz")) if "2025-10-21" not in f]
QTY = 650; SLIPS = (0.002, 0.005); TIMES = (560, 600, 660, 780); EOD = 910
def expiries():
    out = {}; T = set(DAYS)
    for x in DAYS:
        e = d.date.fromisoformat(x)
        for _ in range(15):
            if e.weekday() == (3 if e < d.date(2025, 9, 1) else 1):
                r = e
                while r.isoformat() not in T and r.isoformat() >= x: r -= d.timedelta(days=1)
                if r.isoformat() >= x: out[x] = r.isoformat(); break
            e += d.timedelta(days=1)
    return out
EXP = expiries()
def charges(buy, sell, orders):
    turnover = buy + sell; brokerage = 20 * orders
    exch = turnover * (0.0003503 + 0.000005); sebi = turnover * 0.000001
    return brokerage + sell * 0.001 + exch + sebi + buy * 0.00003 + (brokerage + exch + sebi) * 0.18
def day(x):
    book = {}; atm = {}; spot = {}; chain = {}
    with gzip.open(f"{HIST}/{x}.csv.gz", "rt") as fh:
        for r in csv.DictReader(fh):
            try:
                m = (int(r["ts"]) + 19800) % 86400 // 60; k = float(r["strike"]); off = int(r["offset"])
                c, h, l, o = float(r["close"]), float(r["high"]), float(r["low"]), float(r["open"])
                iv = float(r["iv"] or 0); oi = float(r["oi"] or 0); sp = float(r["spot"])
            except (ValueError, KeyError): continue
            if c <= 0 or not 555 <= m < 930: continue
            book.setdefault((r["type"], k), {})[m] = (o, h, l, c)
            chain.setdefault(m, {})[(r["type"], off)] = (c, iv, oi, k)
            spot[m] = sp
            if off == 0: atm[m] = k
    if len(spot) < 300: return None
    mins = sorted(spot)
    def bar(key, m):
        b = book.get(key, {}); 
        while m >= 555 and m not in b: m -= 1
        return b.get(m)
    def net(buy, sell, orders): return sell - buy - charges(buy, sell, orders)
    def short_leg(key, m0, m1, s, stop=None):
        e = bar(key, m0)
        if not e: return None
        entry = e[3]; sold = entry * (1 - s)
        if stop:
            lvl = entry * (1 + stop)
            for m in range(m0 + 1, m1 + 1):
                b = book[key].get(m)
                if b and b[1] >= lvl: return sold, max(b[0], lvl) * (1 + s)
        x1 = bar(key, m1); return sold, x1[3] * (1 + s)
    def long_leg(key, m0, m1, s, stop=None, target=None, trail=None):
        e = bar(key, m0)
        if not e: return None
        entry = e[3]; cost = entry * (1 + s); peak = entry
        for m in range(m0 + 1, m1 + 1):
            b = book[key].get(m)
            if not b: continue
            if stop and b[2] <= entry * (1 - stop): return cost, min(b[0], entry * (1 - stop)) * (1 - s)
            if trail and b[2] <= peak * (1 - trail): return cost, min(b[0], peak * (1 - trail)) * (1 - s)
            if target and b[1] >= entry * (1 + target): return cost, max(b[0], entry * (1 + target)) * (1 - s)
            peak = max(peak, b[3])
        x1 = bar(key, m1); return cost, x1[3] * (1 - s)
    out = {}; feats = {}
    def f_at(m):
        ch = chain.get(m)
        if not ch or ("CE", 0) not in ch or ("PE", 0) not in ch: return None
        ce, pe = ch[("CE", 0)], ch[("PE", 0)]
        p3, c3 = ch.get(("PE", -3)), ch.get(("CE", 3))
        oc = sum(v[2] for (t, _), v in ch.items() if t == "CE"); op = sum(v[2] for (t, _), v in ch.items() if t == "PE")
        return {"iv": (ce[1] + pe[1]) / 2, "strad": (ce[0] + pe[0]) / spot[m], "skew": (p3[1] - c3[1]) if p3 and c3 and p3[1] and c3[1] else None,
                "pcr": op / oc if oc else None, "spot": spot[m]}
    base = f_at(556) or f_at(557) or f_at(558)
    for t in TIMES:
        if t not in atm or t - 1 not in spot or EOD not in spot: continue
        f = f_at(t - 1)
        if not f or not base: continue
        sp = [spot[m] for m in mins if m < t]
        f |= {"mv_open": f["spot"] / spot[mins[0]] - 1, "mv15": f["spot"] / spot.get(t - 16, spot[mins[0]]) - 1,
              "rng": (max(sp) - min(sp)) / f["spot"], "d_iv": f["iv"] - base["iv"],
              "d_pcr": (f["pcr"] - base["pcr"]) if f["pcr"] and base["pcr"] else None,
              "d_skew": (f["skew"] - base["skew"]) if f["skew"] is not None and base["skew"] is not None else None}
        feats[t] = f
        K = atm[t]; ce, pe = ("CE", K), ("PE", K)
        exits = {560: (660, 780, EOD), 600: (EOD,), 660: (EOD,), 780: (EOD,)}[t]
        for s in SLIPS:
            for m1 in exits:
                for nm, kw in (("", {}), ("_stop25", {"stop": .25}), ("_stop40", {"stop": .40})):
                    if nm and m1 != EOD: continue
                    a, b = short_leg(ce, t, m1, s, **kw), short_leg(pe, t, m1, s, **kw)
                    if a and b: out[(f"SS_{t}_{m1}{nm}", s)] = net((a[1] + b[1]) * QTY, (a[0] + b[0]) * QTY, 4)
                a, b = long_leg(ce, t, m1, s), long_leg(pe, t, m1, s)
                if a and b: out[(f"LS_{t}_{m1}", s)] = net((a[0] + b[0]) * QTY, (a[1] + b[1]) * QTY, 4)
            # short straddle with one stop on the pair: out when the two together cost 30% more (checked on closes)
            a0, b0 = bar(ce, t), bar(pe, t)
            if a0 and b0:
                e0 = a0[3] + b0[3]; xv = None
                for m in range(t + 1, EOD + 1):
                    a1, b1 = bar(ce, m), bar(pe, m)
                    if a1[3] + b1[3] >= e0 * 1.3: xv = a1[3] + b1[3]; break
                if xv is None: a1, b1 = bar(ce, EOD), bar(pe, EOD); xv = a1[3] + b1[3]
                out[(f"SS_{t}_{EOD}_pair30", s)] = net(xv * (1 + s) * QTY, e0 * (1 - s) * QTY, 4)
            for typ, key in (("CE", ce), ("PE", pe)):
                for nm, m1, kw in (("eod", EOD, {}), ("h30", min(t + 30, EOD), {}), ("h60", min(t + 60, EOD), {}),
                                   ("st20tg40", EOD, {"stop": .2, "target": .4}), ("trail20", EOD, {"trail": .2})):
                    r = long_leg(key, t, m1, s, **kw)
                    if r: out[(f"L{typ}_{t}_{nm}", s)] = net(r[0] * QTY, r[1] * QTY, 2)
    sp = [spot[m] for m in mins]
    return {"day": x, "dte": (d.date.fromisoformat(EXP[x]) - d.date.fromisoformat(x)).days if x in EXP else None,
            "open": sp[0], "close": sp[-1], "hi": max(sp), "lo": min(sp), "feats": feats, "out": out}
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p: res = [r for r in p.map(day, DAYS, chunksize=8) if r]
    pickle.dump(res, open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/vol_scenarios.pkl", "wb"))
    print(len(res), "days", res[0]["day"], res[-1]["day"], "| outcomes per day", len(res[len(res)//2]["out"]))
