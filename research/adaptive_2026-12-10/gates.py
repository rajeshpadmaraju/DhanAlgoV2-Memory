"""
Which context rules help the wall fade? Each row is a full engine replay of the 8 days (10 lots, ticks):
version 2's setup, entries allowed only when the rule passes (the rule replaces version 4's entry check).
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/profit_target_2026-12-10")
from lib import *
from regime_check import readings
import bisect
R, ctx = readings()
TS = {d: [x for x, _ in R[d]] for d in DAYS}
def reading(snap):
    d = snap.ts[:10]; t = datetime.fromisoformat(snap.ts).timestamp()
    return R[d][max(bisect.bisect_right(TS[d], t) - 1, 0)][1]

def rule(*parts, min_range=40.0, against=20.0, chase_score=3, edge=0.75):
    def block(engine, snap, option_type):
        r = reading(snap); sgn = 1 if option_type.value == "CE" else -1
        if r.regime == "WARMUP": return "warmup"
        if "range" in parts and r.range30 < min_range: return "dead"
        if "against" in parts and r.move30 * sgn <= -against: return "against"
        if "chase" in parts and r.score * sgn >= chase_score: return "chase"
        if "chase_regime" in parts and r.side == ("CE" if sgn == 1 else "PE"): return "chase regime"
        if "range_only" in parts and r.regime != "RANGE": return "not range"
        if "no_trend" in parts and r.regime in ("TREND_UP", "TREND_DOWN"): return "trend"
        if "edge" in parts and (r.day_high - r.day_low) >= 3 * r.unit and (r.day_pos if sgn == 1 else 1 - r.day_pos) >= edge: return "edge"
        if "with_only" in parts and r.side not in ("BOTH", "CE" if sgn == 1 else "PE"): return "against regime"
        return None
    return block

def run_rule(block, **kw):
    keep = s1v4.entry_block; s1v4.entry_block = block
    try: return all_days(V4, **kw)
    finally: s1v4.entry_block = keep

def row(label, pd, base):
    ts = [t for d in DAYS for t in pd[d]]
    print(f"{label:58s} {total(pd):+9,.0f} trades {len(ts):3d} win {sum(t.net_pnl > 0 for t in ts)/max(len(ts),1):4.0%} worst {min(net(v) for v in pd.values()):+8,.0f} "
          f"days up/down {sum(net(v) > 0 for v in pd.values())}/{sum(net(v) < 0 for v in pd.values())} | " + " ".join(f"{net(pd[d]):+7,.0f}" for d in DAYS))

for ds in (0, 1000):
    print(f"\n######## day stop {'OFF' if ds == 0 else 'ON (1,000 per lot)'}")
    base = all_days(V2, day_stop=ds); row("V2 (no rule)", base, base)
    row("V4 as built (its own range + against rules)", all_days(V4, day_stop=ds), base)
    for label, parts, kw in [
        ("context: range + against (should match V4)", ("range", "against"), {}),
        ("  + don't chase (score with the trade >= 3)", ("range", "against", "chase"), {}),
        ("  + don't chase (score >= 2)", ("range", "against", "chase"), dict(chase_score=2)),
        ("  + don't chase (score >= 4)", ("range", "against", "chase"), dict(chase_score=4)),
        ("  + don't chase (trend regime with the trade)", ("range", "against", "chase_regime"), {}),
        ("  + no trade at all in a trend regime", ("range", "against", "no_trend"), {}),
        ("  + not at the day's edge (top/bottom 25%)", ("range", "against", "edge"), {}),
        ("  + don't chase + not at the edge", ("range", "against", "chase", "edge"), {}),
        ("RANGE regime only", ("range_only",), {}),
        ("RANGE regime only + against", ("range_only", "against"), {}),
        ("TREND-FOLLOW: only WITH the regime (CE in up, PE in down)", ("range", "with_only"), {}),
        ("only don't chase (no range/against rules)", ("chase",), {}),
        ("only range", ("range",), {}),
        ("only against", ("against",), {}),
        ("range 30 + against 20 + chase", ("range", "against", "chase"), dict(min_range=30.0)),
        ("range 50 + against 20 + chase", ("range", "against", "chase"), dict(min_range=50.0)),
        ("range 40 + against 15 + chase", ("range", "against", "chase"), dict(against=15.0)),
        ("range 40 + against 30 + chase", ("range", "against", "chase"), dict(against=30.0)),
    ]:
        row(label, run_rule(rule(*parts, **kw), day_stop=ds), base)
