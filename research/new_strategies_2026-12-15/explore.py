"""Simple 30s simulation of new entry ideas (buy at ask, sell at bid, 10 lots, ~200 charges, day stop 10,000)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from base import *
from datetime import datetime
QTY, CH = 650, 200
def mins(ts): return int(ts[11:13]) * 60 + int(ts[14:16]) + int(ts[17:19]) / 60
class Day:
    def __init__(s, d):
        s.d = d; s.snaps = lib.market(d)[0]; s.m = [mins(x.ts) for x in s.snaps]; s.spot = [x.spot for x in s.snaps]
    def px(s, i, K, ot, side):
        p = s.snaps[i].points.get(K)
        if p is None: return 0.0
        return getattr(p, f"{ot.lower()}_{side}") or getattr(p, f"{ot.lower()}_ltp")
DAYSD = {d: Day(d) for d in D}
def run(signal, stop=.2, arm=.1, trail=.1, target=None, hold=None, start=585, end=840, cool=10, hard=900, days=D, spot_exit=None):
    """signal(day, i) -> (ot, meta) | None. Returns {day: [(entry_min, ot, net, why)]}"""
    out = {}
    for d in days:
        day = DAYSD[d]; tr = []; pos = None; last_exit = -1e9; pnl = 0
        for i in range(len(day.snaps)):
            m = day.m[i]
            if pos:
                bid = day.px(i, pos["K"], pos["ot"], "bid"); e = pos["e"]; why = None
                if bid <= 0: continue
                pos["best"] = max(pos["best"], bid)
                if bid <= e * (1 - stop): why = "stop"
                elif target and bid >= e * (1 + target): why = "target"
                elif arm and pos["best"] >= e * (1 + arm) and bid <= pos["best"] * (1 - trail): why = "trail"
                elif hold and m - pos["m"] >= hold: why = "time"
                elif spot_exit and spot_exit(day, i, pos): why = "spot"
                elif m >= hard: why = "eod"
                if why:
                    net = (bid - e) * QTY - CH; tr.append((pos["m"], pos["ot"], net, why)); pnl += net; pos = None; last_exit = m
                continue
            if not (start <= m <= end) or m - last_exit < cool or pnl <= -10000: continue
            sg = signal(day, i)
            if sg:
                ot, meta = sg; K = day.snaps[i].atm if day.snaps[i].atm in day.snaps[i].points else min(day.snaps[i].points, key=lambda k: abs(k - day.spot[i]))
                e = day.px(i, K, ot, "ask")
                if e > 5: pos = dict(K=K, ot=ot, e=e, m=m, best=e, meta=meta, spot=day.spot[i])
        out[d] = tr
    return out
def line(label, res):
    ts = [t for v in res.values() for t in v]; n = len(ts); w = sum(t[2] > 0 for t in ts); dn = {d: sum(t[2] for t in v) for d, v in res.items()}
    ne = sum(v for d, v in dn.items() if d not in EXPIRY)
    print(f"{label:58s} {sum(dn.values()):+9,.0f} non-exp {ne:+9,.0f} n {n:3d} win {w/max(n,1):4.0%} worst {min(dn.values()):+8,.0f} up/dn {sum(v>0 for v in dn.values())}/{sum(v<0 for v in dn.values())} | " + " ".join(f"{dn[d]/1000:+5.1f}" for d in res))

# ── 15-minute candles from the 30s spot ──
def candles15(day, i, n=1):
    """the last n CLOSED 15-min candles (o,h,l,c) before snapshot i"""
    m = day.m[i]; cur = int(m // 15) * 15; out = []
    for k in range(n, 0, -1):
        a, bnd = cur - 15 * k, cur - 15 * (k - 1)
        xs = [day.spot[j] for j in range(i) if a <= day.m[j] < bnd]
        if len(xs) < 20: return None
        out.append((xs[0], max(xs), min(xs), xs[-1]))
    return out
def candle_break(buf=0, body=0, need_trend=False):
    def f(day, i):
        c = candles15(day, i, 2 if need_trend else 1)
        if not c: return None
        o, h, l, cl = c[-1]; s = day.spot[i]
        if h - l < body: return None
        if s > h + buf and (not need_trend or cl > c[0][3]): return "CE", h
        if s < l - buf and (not need_trend or cl < c[0][3]): return "PE", l
    return f
def candle_fade(buf=0):   # spot pokes beyond the previous 15m candle and we bet it comes back
    def f(day, i):
        c = candles15(day, i)
        if not c: return None
        o, h, l, cl = c[-1]; s = day.spot[i]
        if s > h + buf: return "PE", h
        if s < l - buf: return "CE", l
    return f
# ── rapid OI build ──
def rapid_oi(win=10, pct=.08, lots_min=20000, band=150, mode="with"):
    n = win * 2
    def f(day, i):
        if i < n: return None
        a, c = day.snaps[i - n], day.snaps[i]
        if day.m[i] - day.m[i - n] > win + 2: return None
        best = None
        for K, p in c.points.items():
            q = a.points.get(K)
            if q is None or abs(K - c.spot) > band: continue
            for side, now_, then in (("PE", p.pe_oi, q.pe_oi), ("CE", p.ce_oi, q.ce_oi)):
                if then <= 0 or now_ - then < lots_min: continue
                g = now_ / then - 1
                if g < pct: continue
                if side == "PE" and K >= c.spot: continue      # puts written below spot = support
                if side == "CE" and K <= c.spot: continue
                if best is None or g > best[0]: best = (g, side, K)
        if not best: return None
        g, side, K = best
        ot = ("CE" if side == "PE" else "PE") if mode == "with" else ("PE" if side == "PE" else "CE")
        return ot, K
    return f
if __name__ == "__main__":
    print("per day:", " ".join(d[8:] for d in D), "(01 and 08 = expiry)")
    print("\n## 15-min candle break (go with it)")
    for st, en in ((585, 840), (660, 840), (585, 750)):
        for stop, arm, tr, hold in ((.2, .1, .1, 10), (.15, .1, .1, 20), (.12, .08, .08, None), (.2, .15, .15, 30)):
            line(f"break {st//60}:{st%60:02d}-{en//60}:{en%60:02d} stop{stop} arm{arm} trail{tr} hold{hold}", run(candle_break(), stop, arm, tr, None, hold, st, en))
    for buf, body, nt in ((5, 0, False), (0, 25, False), (0, 0, True), (5, 25, True), (10, 30, True)):
        line(f"break buf{buf} body>={body} trend{nt} 11:00+", run(candle_break(buf, body, nt), .15, .1, .1, None, 20, 660, 840))
        line(f"break buf{buf} body>={body} trend{nt} all day", run(candle_break(buf, body, nt), .15, .1, .1, None, 20, 585, 840))
    print("\n## 15-min candle fade (poke beyond the candle comes back)")
    for stop, target, hold in ((.12, .05, 15), (.12, .08, 20), (.15, .10, 30), (.10, .049, 10)):
        for st in (585, 660):
            line(f"fade {st//60}:{st%60:02d}+ stop{stop} target{target} hold{hold}", run(candle_fade(), stop, None, None, target, hold, st, 840))
    print("\n## rapid OI build")
    for win in (5, 10, 15):
        for pct in (.05, .10, .20):
            for mode in ("with", "against"):
                line(f"OI +{pct:.0%} in {win}m, {mode}; stop.12 target.08 hold20", run(rapid_oi(win, pct, mode=mode), .12, None, None, .08, 20, 630, 840, 15))
    for win, pct in ((10, .10), (15, .10), (10, .05)):
        for stop, arm, tr, hold in ((.12, .08, .08, 30), (.2, .1, .1, None), (.15, .1, .1, 15)):
            line(f"OI +{pct:.0%} in {win}m with; stop{stop} arm{arm} trail{tr} hold{hold}", run(rapid_oi(win, pct), stop, arm, tr, None, hold, 630, 840, 15))
