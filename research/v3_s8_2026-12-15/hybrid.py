"""The hybrid: V3's entries and exits + S8's 'against' rule + S8's expiry-morning momentum, as ONE strategy (one position, one day stop)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from harness import *
ONE = dict(shared_slot=True, joint_stop=True)
def go(label, against=None, **kw):
    keep = cfg.S8_AGAINST_UNITS
    if against is not None: cfg.S8_AGAINST_UNITS = against
    try: r = run(**kw)
    finally: cfg.S8_AGAINST_UNITS = keep
    line(label, as_per(r)); return r
print("per day:", " ".join(d[8:] for d in D), "(01, 08 expiry)")
print("\n## reference"); base = run(); line("V3 alone", as_per(base, lambda t: t.strategy == V3)); line("S8 alone", as_per(base, lambda t: t.strategy == S8))
print("\n## fades only (no expiry-morning trades): which of S8's rules help V3?")
go("V3 + against rule", gate="against", s8_mode="off")
go("V3 + side rule (CE only / PE only in a one-way market)", gate="side_only", s8_mode="off")
go("V3 + against + side", gate="sides", s8_mode="off")
go("V3 + against + side + no trade in a dead market", gate="full", s8_mode="off")
go("V3 + against, only in a moving market", gate="moving", s8_mode="off")
print("\n## the same with S8's expiry-morning trades added (one position at a time, one day stop of 10,000)")
out = {}
out["A"] = go("HYBRID A: V3 + against + expiry mornings", gate="against", s8_mode="momentum", **ONE)
out["B"] = go("HYBRID B: A, and no fades on expiry day", gate="against_noexp", s8_mode="momentum", **ONE)
go("HYBRID C: V3 + against + side + expiry mornings", gate="sides", s8_mode="momentum", **ONE)
go("HYBRID D: C, and no fades on expiry day", gate="sides_noexp", s8_mode="momentum", **ONE)
go("V3 + expiry mornings, no against rule", s8_mode="momentum", **ONE)
print("\n## hybrid A / B with the against limit moved (units of the day's yardstick; 0.5 is S8's)")
for u in (.25, .35, .5, .65, .75, 1.0):
    go(f"A, against {u} units", against=u, gate="against", s8_mode="momentum", **ONE); go(f"B, against {u} units", against=u, gate="against_noexp", s8_mode="momentum", **ONE)
print("\n## hybrid B day by day against its parents")
r = out["B"]
for d in D:
    print(f"\n{d[5:]}  V3 {sum(t.net_pnl for t in base[d] if t.strategy == V3):+,.0f} | S8 {sum(t.net_pnl for t in base[d] if t.strategy == S8):+,.0f} | hybrid B {sum(t.net_pnl for t in r[d]):+,.0f}")
    for t in r[d]:
        was = "V3 took it too" if any(x.strategy == V3 and x.entry_time == t.entry_time for x in base[d]) else ("S8 took it too" if any(x.strategy == S8 and x.entry_time == t.entry_time for x in base[d]) else "new timing")
        print(f"     {t.entry_time[11:16]}-{t.exit_time[11:16]} {'momentum' if 'MOMO' in t.signal_type else 'fade':8s} {t.strike:.0f}{t.option_type.value} {t.lots:2d} lots {t.entry_price:7.2f}->{t.exit_price:7.2f} {t.exit_reason:22s} {t.net_pnl:+8,.0f}  ({was})")
    skipped = [x for x in base[d] if x.strategy == V3 and not any(t.entry_time == x.entry_time for t in r[d])]
    for x in skipped: print(f"     skipped V3 trade {x.entry_time[11:16]} {x.strike:.0f}{x.option_type.value} {x.net_pnl:+8,.0f}")
