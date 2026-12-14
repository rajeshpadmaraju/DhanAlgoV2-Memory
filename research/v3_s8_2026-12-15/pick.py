"""The two single-strategy candidates checked with S8's settings moved one step, and candidate 1 trade by trade."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from harness import *
def go(label, kw, **settings):
    keep = {k: getattr(cfg, k) for k in settings}
    for k, v in settings.items(): setattr(cfg, k, v)
    try: r = run(**kw)
    finally:
        for k, v in keep.items(): setattr(cfg, k, v)
    line(label, as_per(r)); return r
C1 = dict(gate="full", s8_mode="momentum", joint_stop=True, shared_slot=True)
print("per day:", " ".join(d[8:] for d in D))
base = run(); line("V3 alone", as_per(base, lambda t: t.strategy == V3)); line("S8 alone", as_per(base, lambda t: t.strategy == S8))
print("\n## candidate 1: S8 picks, V3 exits, S8's expiry mornings. One setting of S8's reading moved at a time, S8 alone on the same setting underneath")
r1 = go("candidate 1 as it would be built", C1)
for label, st_ in [("against 0.35 units", dict(S8_AGAINST_UNITS=.35)), ("against 0.65 units", dict(S8_AGAINST_UNITS=.65)), ("against rule off", dict(S8_AGAINST_UNITS=0.0)),
                   ("dead below 0.8 units", dict(CTX_DEAD_RANGE_UNITS=.8)), ("dead below 1.2 units", dict(CTX_DEAD_RANGE_UNITS=1.2)),
                   ("trend needs score 2", dict(CTX_TREND_SCORE=2)), ("trend needs score 4", dict(CTX_TREND_SCORE=4)),
                   ("one-way market ignored (both sides)", dict(S8_TREND_MODE="both")), ("fixed yardstick 40", dict(CTX_UNIT_MIN=40.0, CTX_UNIT_MAX=40.0))]:
    go("  cand 1, " + label, C1, **st_)
    keep = {k: getattr(cfg, k) for k in st_}
    for k, v in st_.items(): setattr(cfg, k, v)
    try: rr = run()
    finally:
        for k, v in keep.items(): setattr(cfg, k, v)
    line("    S8 alone, " + label, as_per(rr, lambda t: t.strategy == S8))
print("\n## V3's exit settings moved, candidate 1")
for st_ in [dict(S1V3_BOUNCE_WAIT_SEC=0), dict(S1V3_PROFIT_WAIT_SEC=0), dict(S1V3_PROFIT_LIMIT_PCT=.02), dict(S1V3_PROFIT_LIMIT_PCT=.05), dict(S1V3_PROFIT_WAIT_SEC=120), dict(S1V3_PROFIT_WAIT_SEC=300)]:
    go("  cand 1, " + str(st_), C1, **st_)
print("\n## candidate 1 trade by trade")
for d in D:
    print(f"\n{d[5:]}  S8 {sum(t.net_pnl for t in base[d] if t.strategy == S8):+,.0f} | V3 {sum(t.net_pnl for t in base[d] if t.strategy == V3):+,.0f} | candidate 1 {sum(t.net_pnl for t in r1[d]):+,.0f}")
    for t in r1[d]:
        s = [x for x in base[d] if x.strategy == S8 and abs((dt(x.entry_time) - dt(t.entry_time)).total_seconds()) <= 180 and x.strike == t.strike and x.option_type == t.option_type]
        print(f"     {t.entry_time[11:16]}-{t.exit_time[11:16]} {'momentum' if 'MOMO' in t.signal_type else 'fade':8s} {t.strike:.0f}{t.option_type.value} {t.lots:2d} lots {t.entry_price:7.2f}->{t.exit_price:7.2f} {t.exit_reason:22s} {t.net_pnl:+8,.0f}" + (f"   S8 on the same trade: {s[0].exit_price:.2f} {s[0].exit_reason} {s[0].net_pnl:+,.0f}" if s else "   (S8 did not take it)"))
    for x in base[d]:
        if x.strategy == S8 and not any(abs((dt(x.entry_time) - dt(t.entry_time)).total_seconds()) <= 180 and x.strike == t.strike for t in r1[d]):
            print(f"     S8 trade not in candidate 1: {x.entry_time[11:16]} {x.strike:.0f}{x.option_type.value} {x.net_pnl:+,.0f}")
