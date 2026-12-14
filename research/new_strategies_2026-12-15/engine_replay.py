"""The six lab strategies (S9-S14) through the real engine: 10 recorded days, 10 lots, day stop 1,000 per lot, ticks, primed context."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from base import *
import statistics as st
LAB = list(cfg.LAB_STRATEGY_IDS)
def days(sid, **kw):
    keep = {k: getattr(cfg, k) for k in kw}
    for k, v in kw.items(): setattr(cfg, k, v)
    try: return lib.all_days(sid, day_stop=1000)
    finally:
        for k, v in keep.items(): setattr(cfg, k, v)
def row(label, pd):
    ts = [t for d in D for t in pd[d]]; w = [t.net_pnl for t in ts if t.net_pnl > 0]; l = [t.net_pnl for t in ts if t.net_pnl <= 0]
    print(f"{label:44s} {lib.total(pd):+9,.0f} n {len(ts):3d} win {len(w)/max(len(ts),1):4.0%} avg win {sum(w)/max(len(w),1):+7,.0f} avg loss {sum(l)/max(len(l),1):+7,.0f} worst trade {min([t.net_pnl for t in ts] or [0]):+8,.0f} "
          f"worst day {min(lib.net(v) for v in pd.values()):+8,.0f} up/dn {sum(lib.net(v)>0 for v in pd.values())}/{sum(lib.net(v)<0 for v in pd.values())} | " + " ".join(f"{lib.net(pd[d])/1000:+5.1f}" for d in D))
    return pd
if __name__ == "__main__":
    print("per day:", " ".join(f"{d[8:]:>5s}" for d in D), "(01, 08 expiry; 01 and 02 partly recorded)")
    base = {s: row(s, days(s)) for s in LAB}
    if "-v" in sys.argv:
        for s in LAB:
            print("\n==", s)
            for d in D:
                for t in base[s][d]:
                    print(f"  {d[5:]} {t.entry_time[11:16]}->{t.exit_time[11:16]} {t.signal_type:18s} {t.strike:.0f}{t.option_type.value} {t.entry_price:7.2f}->{t.exit_price:7.2f} {t.exit_reason:18s} {t.net_pnl:+8,.0f} | {t.notes[1][:150]}")
    if "-s" in sys.argv:
        print("\n## each setting moved one step (engine)")
        for sid, grid in {
            "S9_OI_SURGE": [dict(S9_MIN_GROWTH=g) for g in (.15, .25)] + [dict(S9_WINDOW_MIN=w) for w in (10, 20)] + [dict(S9_MIN_ADDED=a) for a in (10000, 30000)] + [dict(S9_BAND_POINTS=b) for b in (100, 200)],
            "S10_CANDLE_BREAK": [dict(S10_BREAK_BUFFER_POINTS=x) for x in (5, 8, 12, 15)],
            "S11_TWO_HOUR_TREND": [dict(S11_PULLBACK_POINTS=x) for x in (5, 12)] + [dict(S11_TREND_UNITS=x) for x in (.75, 1.5)] + [dict(S11_TURN_MIN=x) for x in (1, 3)],
            "S12_SNAP_BACK": [dict(S12_STRETCH_UNITS=x) for x in (1.5, 1.75, 2.25)] + [dict(S12_STALL_MIN=x) for x in (3, 4, 7)],
            "S13_WRITER_FLOW": [dict(S13_MIN_FLOW=x) for x in (.02, .04)] + [dict(S13_WINDOW_MIN=x) for x in (10, 20)],
            "S14_SURGE_FLOW": [dict(S14_MIN_GROWTH=x) for x in (.05, .15)],
        }.items():
            for kw in grid: row(f"{sid.split('_')[0]} {kw}", days(sid, **kw))
        print("\n## the shared exit moved (all six together)")
        for kw in [dict(), dict(LAB_TRAIL_ARM_PCT=.06), dict(LAB_TRAIL_ARM_PCT=.10), dict(LAB_TRAIL_PCT=.06), dict(LAB_TRAIL_PCT=.10), dict(LAB_MAX_HOLD_MINUTES=20), dict(LAB_MAX_HOLD_MINUTES=45)]:
            tot = {s: lib.total(days(s, **kw)) for s in LAB}
            print(f"{str(kw):36s} sum {sum(tot.values()):+9,.0f} | " + " ".join(f"{s.split('_')[0]} {v:+8,.0f}" for s, v in tot.items()))
    if "-t" in sys.argv:
        print("\n## stops on the 30s check only (LAB_TICK_STOPS off)")
        for s in LAB: row(s + " 30s only", days(s, LAB_TICK_STOPS=False))
        print("\n## the premium stop moved (it is part of each strategy's params, so those are swapped)")
        import dataclasses
        for pct in (.08, .10, .12, .15, .20):
            keep = {s: cfg.STRATEGY_REGISTRY[s] for s in LAB}
            for s in LAB: cfg.STRATEGY_REGISTRY[s] = dataclasses.replace(keep[s], params=dataclasses.replace(keep[s].params, sl_premium_pct=pct))
            tot = {s: lib.total(days(s)) for s in LAB}
            cfg.STRATEGY_REGISTRY.update(keep)
            print(f"stop {pct:.0%}  sum {sum(tot.values()):+9,.0f} | " + " ".join(f"{s.split('_')[0]} {v:+8,.0f}" for s, v in tot.items()))
