"""S16 as built against the researched rule (S15 + 'support rose 2%+ in 2 min'), and S15 itself unchanged."""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
def row(label, pd):
    ts = [t for d in D for t in pd[d]]
    print(f"{label:34s} {lib.total(pd):+9,.0f} n {len(ts):3d} win {sum(t.net_pnl>0 for t in ts)/max(len(ts),1):4.0%} worst day {min(lib.net(v) for v in pd.values()):+8,.0f} worst trade {min(t.net_pnl for t in ts):+8,.0f} up/dn {sum(lib.net(v)>0 for v in pd.values())}/{sum(lib.net(v)<0 for v in pd.values())} | " + " ".join(f"{lib.net(pd[d])/1000:+5.1f}" for d in D))
s15 = lib.all_days("S15_HYBRID", day_stop=1000); s16 = lib.all_days("S16_HYBRID_GROWTH", day_stop=1000)
row("S15 as built (was +134,872)", s15); row("S16 (research: +122,730, n 26)", s16)
keep = cfg.S16_MIN_WALL_GROWTH; cfg.S16_MIN_WALL_GROWTH = 0.0
z = lib.all_days("S16_HYBRID_GROWTH", day_stop=1000); cfg.S16_MIN_WALL_GROWTH = keep
k = lambda t: (t.entry_time, t.strike, t.option_type.value, t.lots, t.entry_price, t.exit_time, t.exit_price, t.exit_reason, round(t.net_pnl, 2))
print("S16 with the rule at 0 trades exactly like S15:", all([k(t) for t in z[d]] == [k(t) for t in s15[d]] for d in D))
for g in (.01, .015, .025, .03):
    cfg.S16_MIN_WALL_GROWTH = g; row(f"  S16 at {g:.1%}", lib.all_days("S16_HYBRID_GROWTH", day_stop=1000))
cfg.S16_MIN_WALL_GROWTH = keep
print()
for d in D:
    print(f"{d[5:]}  S15 {lib.net(s15[d]):+8,.0f} ({len(s15[d])})  S16 {lib.net(s16[d]):+8,.0f} ({len(s16[d])})")
    for t in s16[d]:
        g = [n for n in t.notes if n.startswith("Growth rule")]
        print(f"      {t.entry_time[11:16]}-{t.exit_time[11:16]} {t.signal_type:14s} {t.strike:.0f}{t.option_type.value} {t.lots:2d} lots {t.entry_price:7.2f}->{t.exit_price:7.2f} {t.exit_reason:20s} {t.net_pnl:+8,.0f}  {g[0][13:] if g else ''}")
