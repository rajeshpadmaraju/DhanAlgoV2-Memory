"""Does S12's two-year loss depend on how the 1-minute test works? Same run as s12_years.py with one thing changed at a time. Run after it."""
import bisect, statistics as st
from concurrent.futures import ProcessPoolExecutor
import s12_years as y
hist = y.hist; _bars_ticks = hist.ticks; _ld = hist.load
def kind_path(bars, sid, a, b):
    """the good extreme of each minute comes first (the as-built test: the bad one first in a rising minute, the good one first in a falling one)"""
    v = bars.get(sid, []); i = max(bisect.bisect_left(v, (a - 60,)), 0); o = []
    for t, O, H_, L, C in v[i:i + 3]:
        w = ((0, O), (20, H_), (40, L), (60, C))
        for (t1, p1), (t2, p2) in zip(w, w[1:]):
            for q in range(2, 21, 2):
                if a < t + t1 + q <= b: o.append((t + t1 + q, round(p1 + (p2 - p1) * q / 20, 2)))
    return o
def load_minute(day):
    s, b = _ld(day); return [x for x in s if x.ts[17:19] == "00"], b
def load_half(day):
    s, b = _ld(day); return [x for x in s if x.ts[17:19] == "30"], b
V = {"as built": {}, "good extreme first": dict(ticks=kind_path), "stops only at the 30 s check": dict(use_ticks=False), "check only at the full minute": dict(load=load_minute), "check only at the half minute": dict(load=load_half)}
def go(a):
    name, day = a; v = V[name]; hist.ticks = v.get("ticks", _bars_ticks); hist.load = v.get("load", _ld)
    return name, day, [t.net_pnl for t in hist.run(day, [y.S], use_ticks=v.get("use_ticks", True)) if t.strategy == y.S]
if __name__ == "__main__":
    days = [x for x in y.GOOD if x >= "2025-01-01"]
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(go, [(n, x) for x in days for n in V], chunksize=10))
    for n in V:
        z = {x: p for m, x, p in R if m == n}; P = [q for p in z.values() for q in p]; f = lambda a: sum(sum(p) for x, p in z.items() if x[:4] == a)
        up = sum(sum(sum(p) for x, p in z.items() if x[:7] == mo) > 0 for mo in {x[:7] for x in days})
        print(f"{n:30s} {len(P)} trades, {sum(q > 0 for q in P) / len(P):.0%} won, 2025 {f('2025'):+,.0f}, 2026 {f('2026'):+,.0f}, both {sum(P):+,.0f}, per trade {st.mean(P):+,.0f} (t {st.mean(P) / (st.stdev(P) / len(P) ** .5):.1f}), months up {up}/24")
