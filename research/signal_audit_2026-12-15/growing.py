"""'The wall must be growing, a tie is not enough' (OIM build threshold 1 instead of 0), day by day and trade by trade, for V2, V3, S15 and S8."""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
CASES = [("S1_FADE_V2", "S1V2_OIM_BUILD_THRESHOLD"), ("S1_FADE_V3", "S1V3_OIM_BUILD_THRESHOLD"), ("S15_HYBRID", "S15_OIM_BUILD_THRESHOLD"), ("S8_ADAPTIVE", "S8_OIM_BUILD_THRESHOLD")]
def run(sid, name, value):
    keep = getattr(cfg, name); setattr(cfg, name, value)
    try: return b.s8_days(1000) if sid == "S8_ADAPTIVE" else lib.all_days(sid, day_stop=1000)
    finally: setattr(cfg, name, keep)
def k(t): return (t.entry_time[:16], t.strike, t.option_type.value)
def stat(pd):
    ts = [t for d in D for t in pd[d]]; w = [t.net_pnl for t in ts if t.net_pnl > 0]; l = [t.net_pnl for t in ts if t.net_pnl <= 0]; dn = [lib.net(pd[d]) for d in D]
    return f"net {sum(dn):+,.0f} | trades {len(ts)} | won {len(w)} ({len(w)/max(len(ts),1):.0%}) | avg win {sum(w)/max(len(w),1):+,.0f} | avg loss {sum(l)/max(len(l),1):+,.0f} | worst trade {min([t.net_pnl for t in ts] or [0]):+,.0f} | worst day {min(dn):+,.0f} | days up/down {sum(x>0 for x in dn)}/{sum(x<0 for x in dn)}"
for sid, name in CASES:
    a, g = run(sid, name, 0), run(sid, name, 1)
    print(f"\n{'=' * 20} {sid}\nas built : {stat(a)}\nwith rule: {stat(g)}")
    print("day    as built (trades)   with rule (trades)   change")
    for d in D:
        print(f"{d[5:]}  {lib.net(a[d]):+9,.0f} ({len(a[d]):2d})      {lib.net(g[d]):+9,.0f} ({len(g[d]):2d})      {lib.net(g[d]) - lib.net(a[d]):+9,.0f}")
    drop = [t for d in D for t in a[d] if k(t) not in {k(x) for x in g[d]}]; new = [t for d in D for t in g[d] if k(t) not in {k(x) for x in a[d]}]
    same_a = sum(t.net_pnl for d in D for t in a[d] if k(t) in {k(x) for x in g[d]}); same_g = sum(t.net_pnl for d in D for t in g[d] if k(t) in {k(x) for x in a[d]})
    print(f"kept in both: {sum(1 for d in D for t in a[d] if k(t) in {k(x) for x in g[d]})} trades, {same_a:+,.0f} as built / {same_g:+,.0f} with the rule")
    print(f"no longer taken: {len(drop)} trades, {sum(t.net_pnl > 0 for t in drop)} won, {sum(t.net_pnl for t in drop):+,.0f}")
    print(f"taken only with the rule: {len(new)} trades, {sum(t.net_pnl > 0 for t in new)} won, {sum(t.net_pnl for t in new):+,.0f}")
    for d in D:
        dd = [t for t in drop if t.entry_time[:10] == d]; nn = [t for t in new if t.entry_time[:10] == d]
        if dd or nn:
            print(f"  {d[5:]} dropped: " + (", ".join(f"{t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+,.0f}" for t in dd) or "none"))
            print(f"        new    : " + (", ".join(f"{t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+,.0f}" for t in nn) or "none"))
