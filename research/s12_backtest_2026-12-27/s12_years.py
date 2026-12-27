"""
S12 Snap Back as built, every trading day 1 Jan 2025 - 24 Dec 2026 (user, 27 Dec 2026).
Real engine (research/history/hist.py), today's settings: 10 lots (650), 10:30-14:00, day stop Rs 1,000 per lot, after charges.
NIFTY: Dhan's own exact 1-minute candles (data/server/nifty), not the option history's spot column, both for the signal and for the
yardstick of the previous days. Options: Dhan's 1-minute option history. No bid/ask in it: 0.12% either side assumed + the paper model's 0.5%.
Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import sys, os, gzip, json, collections, dataclasses, pickle, statistics as st, datetime as d
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "history"))
import hist
from concurrent.futures import ProcessPoolExecutor
S = "S12_SNAP_BACK"; CTXF = hist.B + "/data/server/history/s12_context_exact.pkl"
NIFTY = collections.defaultdict(dict); SRC = {}
for y in (2024, 2025, 2026):
    with gzip.open(hist.B + f"/data/server/nifty/nifty-1m-{y}.csv.gz", "rt") as fh:
        next(fh)
        for line in fh:
            p = line.rstrip().split(","); day = d.datetime.fromtimestamp(int(p[0]), d.timezone.utc).strftime("%Y-%m-%d")
            if day >= "2024-12-01": NIFTY[day][int(p[0]) - 19800] = float(p[4]); SRC[day] = p[5]
_load = hist.load
def load(day):
    snaps, bars = _load(day); close = NIFTY[day]; out = []; last = None
    for s in snaps:
        t = int(d.datetime.fromisoformat(s.ts).timestamp()); minute = (t // 60 - 1) * 60      # the minute that has just ended
        last = close.get(minute, last)
        if last is None: continue
        out.append(dataclasses.replace(s, spot=last, atm=min(s.points, key=lambda k: abs(k - last))))
    return out, bars
hist.load = load
ALL = [x for x in hist.DAYS if x >= "2024-12-02"]
GOOD = [x for x in ALL if SRC.get(x) in ("dhan", "ticks") and len(NIFTY[x]) >= 370]
def ctx():
    if os.path.exists(CTXF): return pickle.load(open(CTXF, "rb"))
    c = hist.MarketContext()
    for x in GOOD:
        for s in load(x)[0]: c.observe(s, None)
    pickle.dump(c.days, open(CTXF, "wb")); return c.days
hist.context_days = ctx
def warm(day): _load(day)
def one(day):
    return day, [dict(day=day, e=t.entry_time[11:19], x=t.exit_time[11:19], k=t.strike, ot=t.option_type.value, ep=t.entry_price, xp=t.exit_price, q=t.quantity,
                      why=t.exit_reason, net=t.net_pnl, gross=t.gross_pnl, spot=t.entry_spot, note=[n for n in t.notes if "session average" in n][:1]) for t in hist.run(day, [S]) if t.strategy == S]
def table(R, days, key, lab):
    print(f"\n{lab:8s} days traded  up  trades won  win%        net | per trade | best day        worst day")
    for m in sorted({key(x) for x in days}):
        D = [x for x in days if key(x) == m]; T = [t for x in D for t in R[x]]; day = {x: sum(t["net"] for t in R[x]) for x in D if R[x]}
        if not T: print(f"{m:8s} {len(D):4d}      0   0      0"); continue
        b, w = max(day, key=day.get), min(day, key=day.get); won = sum(t["net"] > 0 for t in T); n = sum(t["net"] for t in T)
        print(f"{m:8s} {len(D):4d} {len(day):6d} {sum(v > 0 for v in day.values()):3d}  {len(T):5d} {won:3d} {won / len(T):5.0%} {n:+10,.0f} | {n / len(T):+8,.0f} | {b[5:]} {day[b]:+8,.0f}  {w[5:]} {day[w]:+8,.0f}")
def summary(R, days, name):
    T = [t for x in days for t in R[x]]; day = [sum(t["net"] for t in R[x]) for x in days]; net = sum(day); w = [t["net"] for t in T if t["net"] > 0]; l = [t["net"] for t in T if t["net"] <= 0]
    eq = pk = dd = 0
    for v in day: eq += v; pk = max(pk, eq); dd = min(dd, eq - pk)
    td = [v for v, x in zip(day, days) if R[x]]; pt = [t["net"] for t in T]
    raw = sum(t["q"] * (t["xp"] / (1 - hist.HALF) - t["ep"] / (1.005 * (1 + hist.HALF))) for t in T)
    print(f"\n== {name}: {len(days)} days, {len(td)} with a trade ({sum(v > 0 for v in td)} up), {len(T)} trades, {len(w)} won ({len(w) / len(T):.0%}), net {net:+,.0f}, before charges {sum(t['gross'] for t in T):+,.0f}, "
          f"no spread/slippage/charges about {raw:+,.0f}")
    print(f"   per trade {st.mean(pt):+,.0f} (t = {st.mean(pt) / (st.stdev(pt) / len(pt) ** .5):.2f}) | average win {st.mean(w):+,.0f}, average loss {st.mean(l):+,.0f} | best trade {max(pt):+,.0f}, worst {min(pt):+,.0f} | "
          f"largest fall from a high {dd:+,.0f} | days at -10,000 or worse {sum(v <= -10000 for v in td)}")
    print("   exits:", {k: (n, sum(t["net"] > 0 for t in T if t["why"] == k), round(sum(t["net"] for t in T if t["why"] == k))) for k, n in collections.Counter(t["why"] for t in T).most_common()}, "(count, won, net)")
    print("   side:", {o: (sum(t["ot"] == o for t in T), round(sum(t["net"] for t in T if t["ot"] == o))) for o in ("CE", "PE")})
if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex: list(ex.map(warm, ALL))
    ctx(); days = [x for x in GOOD if x >= "2025-01-01"]
    print("days in the option history:", sum(x >= "2025-01-01" for x in ALL), "| used:", len(days), "| left out (no full exact candles):", sorted(x for x in ALL if x not in GOOD and x >= "2025-01-01"), "| last day", days[-1])
    with ProcessPoolExecutor(8) as ex: R = dict(ex.map(one, days))
    json.dump(R, open(H + "/trades_years.json", "w"), indent=1)
    table(R, days, lambda x: x[:7], "Month"); table(R, days, lambda x: x[:4], "Year")
    for n, f in (("2025", lambda x: x[:4] == "2025"), ("2026", lambda x: x[:4] == "2026"), ("2026 before December", lambda x: "2026-01" <= x[:7] <= "2026-11"), ("December 2026", lambda x: x[:7] == "2026-12"), ("Both years", lambda x: True)):
        summary(R, [x for x in days if f(x)], n)
    print("\nDecember 2026, trade by trade:")
    for x in days:
        if x[:7] == "2026-12":
            for t in R[x]: print("  ", x, t["e"], f"{t['k']:.0f}{t['ot']}", t["ep"], "->", t["x"], t["xp"], t["why"], round(t["net"]))
