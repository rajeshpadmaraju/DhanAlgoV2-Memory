"""The surviving ideas: every exit set and start time, plus two-signal combinations."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from explore2 import *
def both(f, g):
    def h(day, i):
        a = f(day, i)
        if not a: return None
        b_ = g(day, i)
        return a if b_ and b_[0] == a[0] else None
    return h
def flow_ok(win=15, thr=.0):   # direction of the writers' flow, any size above thr
    def f(day, i):
        x = flow(day, i, win)
        if x is None or abs(x) <= thr: return None
        return ("CE" if x > 0 else "PE"), x
    return f
EX = EXITS + [(.12, .08, .08, None, None), (.15, .08, .08, None, 45), (.12, .10, .10, None, 30), (.10, .08, .08, None, 30)]
CAND = {
 "OI surge 20%/15m": lambda: rapid_oi(15, .20, 20000), "OI surge 20%/10m": lambda: rapid_oi(10, .20, 20000), "OI surge 10%/15m": lambda: rapid_oi(15, .10, 20000),
 "candle break buf10 trend": lambda: candle_break(10, 0, True), "candle break buf8 trend": lambda: candle_break(8, 0, True), "candle break buf12 trend": lambda: candle_break(12, 0, True), "candle break buf15 trend": lambda: candle_break(15, 0, True),
 "2h trend pullback 8": lambda: two_hour(120, 1.0, 8, "trend"), "2h trend pullback 12": lambda: two_hour(120, 1.0, 12, "trend"), "2h trend 0.75u pull 10": lambda: two_hour(120, .75, 10, "trend"),
 "stretch 2u stall 5": lambda: revert(2.0, 5), "stretch 1.75u stall 5": lambda: revert(1.75, 5), "stretch 2.25u stall 5": lambda: revert(2.25, 5), "stretch 2u stall 4": lambda: revert(2.0, 4),
 "flow 15m 3%": lambda: flow_sig(15, .03, 0), "flow 15m 4%": lambda: flow_sig(15, .04, 0), "flow 20m 3%": lambda: flow_sig(20, .03, 0),
 "COMBO candle break buf10 + flow agrees": lambda: both(candle_break(10, 0, False), flow_ok(15)),
 "COMBO candle break buf5 + flow agrees": lambda: both(candle_break(5, 0, False), flow_ok(15)),
 "COMBO candle break buf5 + flow 1%": lambda: both(candle_break(5, 0, False), flow_ok(15, .01)),
 "COMBO OI surge 10% + flow agrees": lambda: both(rapid_oi(15, .10, 20000), flow_ok(15)),
 "COMBO stretch 1.5u + flow agrees": lambda: both(revert(1.5, 5), flow_ok(15)),
 "COMBO candle break buf5 trend + flow": lambda: both(candle_break(5, 0, True), flow_ok(15)),
}
for name, mk in CAND.items():
    rows = []
    for st_ in (630, 660, 675):
        for ex in EX:
            r = run(mk(), ex[0], ex[1], ex[2], ex[3], ex[4], st_, 840, 15)
            dn = {d: sum(t[2] for t in v) for d, v in r.items()}; ts = [t for v in r.values() for t in v]
            rows.append((sum(dn.values()), st_, ex, len(ts), sum(t[2] > 0 for t in ts), min(dn.values()), dn, min([t[2] for t in ts] or [0])))
    tot = [r[0] for r in rows]
    print(f"\n{name}: positive {sum(t>0 for t in tot)}/{len(tot)}, median {st.median(tot):+,.0f}")
    for ex in EX:
        v = [r for r in rows if r[2] == ex]
        print(f"   exit stop {ex[0]} arm {ex[1]} trail {ex[2]} target {ex[3]} hold {ex[4]}: " + "  ".join(f"{r[1]//60}:{r[1]%60:02d} {r[0]:+8,.0f} n{r[3]:2d} w{r[4]:2d} worst day {r[5]:+7,.0f} worst trade {r[7]:+7,.0f}" for r in v))
