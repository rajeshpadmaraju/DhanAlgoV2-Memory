"""Stress test of 'sell the ATM straddle on expiry day, a stop on each leg': harsher stop fills, a minimum slippage in
points, other entry times and stop sizes, and 1 lot of wings is NOT tested (wing prices are unreliable in this data)."""
import gzip, csv, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
from extract import HIST, DAYS, EXP, QTY, charges, EOD
EXPD = [x for x in DAYS if EXP.get(x) == x]
def load(x):
    book = {}; atm = {}; spot = {}
    with gzip.open(f"{HIST}/{x}.csv.gz", "rt") as fh:
        for r in csv.DictReader(fh):
            try:
                m = (int(r["ts"]) + 19800) % 86400 // 60; k = float(r["strike"]); c = float(r["close"])
                if c <= 0 or not 555 <= m < 930: continue
                book.setdefault((r["type"], k), {})[m] = (float(r["open"]), float(r["high"]), float(r["low"]), c)
                spot[m] = float(r["spot"])
                if int(r["offset"]) == 0: atm[m] = k
            except (ValueError, KeyError): continue
    return book, atm, spot
def sim(x):
    book, atm, spot = load(x); out = {}
    def bar(key, m):
        b = book.get(key, {})
        while m >= 555 and m not in b: m -= 1
        return b.get(m)
    for t in (560, 570, 585, 600, 630):
        if t not in atm: continue
        K = atm[t]
        for stop in (.15, .20, .25, .30, .40, .50, None):
            for mode in ("level", "high", "next"):          # stop fill: at the level / at that minute's high / at the next minute's close
                for exit_m in (EOD, 870, 780):
                    buy = sell = 0.0; ok = True; stops = 0
                    for typ in ("CE", "PE"):
                        key = (typ, K); e = bar(key, t)
                        if not e: ok = False; break
                        entry = e[3]; slip = lambda p: max(p * 0.005, 0.10)      # 0.5% or 10 paise a fill, whichever is more
                        sell += entry - slip(entry); px = None
                        if stop:
                            for m in range(t + 1, exit_m + 1):
                                b = book[key].get(m)
                                if b and b[1] >= entry * (1 + stop):
                                    px = max(b[0], entry * (1 + stop)) if mode == "level" else b[1] if mode == "high" else (bar(key, m + 1) or b)[3]
                                    stops += 1; break
                        if px is None: px = bar(key, exit_m)[3]
                        buy += px + slip(px)
                    if ok: out[(t, stop, mode, exit_m)] = ((sell - buy) * QTY - charges(buy * QTY, sell * QTY, 4), stops, (bar(("CE", K), t)[3] + bar(("PE", K), t)[3]) / spot[t])
    return x, out
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p: R = dict(p.map(sim, EXPD, chunksize=4))
    def stat(v):
        n = len(v); m = st.mean(v); sd = st.pstdev(v); return f"{n:3d} {m:+7,.0f} {sum(a > 0 for a in v)/n:4.0%} t{m/(sd/n**.5):+5.1f}"
    def line(key, label):
        per = []
        for yrs in (("2022", "2023", "2024"), ("2025",), ("2026",)):
            v = [o[key][0] for x, o in R.items() if x[:4] in yrs and key in o]; per.append(stat(v))
        allv = [o[key][0] for x, o in R.items() if key in o]
        print(f"{label:52s} | 22-24 {per[0]} | 2025 {per[1]} | 2026 {per[2]} | worst {min(allv):+9,.0f} | total {sum(allv):+11,.0f}")
    print(f"expiry days: {len(EXPD)}; ATM straddle at 09:20 = {st.median([o[(560,.25,'level',EOD)][2] for o in R.values() if (560,.25,'level',EOD) in o]):.2%} of NIFTY (median)")
    print("All lines: 650 qty, charges, slippage 0.5% or 10 paise per fill (whichever is more).\n")
    print("-- how the stop is filled (09:20 entry, 25% stop, exit 15:10) --")
    for mode, w in (("level", "at the stop price"), ("next", "at the NEXT minute's close"), ("high", "at that minute's HIGH (worst case)")): line((560, .25, mode, EOD), "stop filled " + w)
    print("\n-- stop size (09:20 entry, stop filled at the next minute's close) --")
    for stop in (.15, .20, .25, .30, .40, .50, None): line((560, stop, "next", EOD), f"stop {'none' if stop is None else format(stop, '.0%')}")
    print("\n-- entry time (25% stop, next minute's close) --")
    for t in (560, 570, 585, 600, 630): line((t, .25, "next", EOD), f"entry {t//60:02d}:{t%60:02d}")
    print("\n-- exit time (09:20, 25% stop, next minute's close) --")
    for e in (780, 870, EOD): line((560, .25, "next", e), f"exit {e//60:02d}:{e%60:02d}")
    key = (560, .25, "next", EOD)
    print("\n-- year by year, the middle version (09:20, 25% stop at the next minute's close, exit 15:10) --")
    for y in ("2022", "2023", "2024", "2025", "2026"):
        v = [(o[key][0], x) for x, o in R.items() if x[:4] == y and key in o]; n = [a for a, _ in v]
        run = peak = dd = 0
        for a in n: run += a; peak = max(peak, run); dd = min(dd, run - peak)
        print(f"  {y}: {stat(n)}  total {sum(n):+10,.0f}  worst day {min(v)[0]:+9,.0f} ({min(v)[1]})  deepest fall from a peak {dd:+9,.0f}  both legs stopped on {sum(o[key][1]==2 for x,o in R.items() if x[:4]==y and key in o)} days")
    import pickle; pickle.dump(R, open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/vol_expiry_robust.pkl", "wb"))
