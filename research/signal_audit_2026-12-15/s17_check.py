"""S17 as built against the researched rule (V3 + 'not after a 2%+ fall of the wall in 10 min'), day by day against V3."""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
V3, S17 = "S1_FADE_V3", "S17_STEADY_WALL"
def row(label, pd):
    ts = [t for d in D for t in pd[d]]
    print(f"{label:34s} {lib.total(pd):+9,.0f} n {len(ts):3d} win {sum(t.net_pnl>0 for t in ts)/max(len(ts),1):4.0%} worst day {min(lib.net(v) for v in pd.values()):+8,.0f} worst trade {min(t.net_pnl for t in ts):+8,.0f} up/dn {sum(lib.net(v)>0 for v in pd.values())}/{sum(lib.net(v)<0 for v in pd.values())} | " + " ".join(f"{lib.net(pd[d])/1000:+5.1f}" for d in D))
def run(**kw):
    keep = {k: getattr(cfg, k) for k in kw}
    for k, v in kw.items(): setattr(cfg, k, v)
    try: return lib.all_days(S17, day_stop=1000)
    finally:
        for k, v in keep.items(): setattr(cfg, k, v)
v3 = lib.all_days(V3, day_stop=1000); s17 = run()
row("V3 as built (was +94,277)", v3); row("S17 (research: +167,995, n 63)", s17)
k = lambda t: (t.entry_time, t.strike, t.option_type.value, t.lots, t.entry_price, t.exit_time, t.exit_price, t.exit_reason, round(t.net_pnl, 2))
z = run(S17_MAX_WALL_FALL=0.0); print("S17 with the rule off trades exactly like V3:", all([k(t) for t in z[d]] == [k(t) for t in v3[d]] for d in D))
for f in (.01, .015, .025, .03, .04): row(f"  fall limit {f:.1%}", run(S17_MAX_WALL_FALL=f))
for st_ in (10, 16, 24, 30): row(f"  window {st_ / 2:.0f} min", run(S17_WALL_FALL_STEPS=st_))
print()
kk = lambda t: (t.entry_time[:16], t.strike, t.option_type.value)
for d in D:
    a, g = v3[d], s17[d]
    print(f"{d[5:]}  V3 {lib.net(a):+8,.0f} ({len(a)})   S17 {lib.net(g):+8,.0f} ({len(g)})   change {lib.net(g) - lib.net(a):+8,.0f}")
    dd = [t for t in a if kk(t) not in {kk(x) for x in g}]; nn = [t for t in g if kk(t) not in {kk(x) for x in a}]
    if dd: print("        V3 trades S17 did not take: " + ", ".join(f"{t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+,.0f}" for t in dd))
    if nn: print("        S17 trades V3 did not take: " + ", ".join(f"{t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+,.0f}" for t in nn))
