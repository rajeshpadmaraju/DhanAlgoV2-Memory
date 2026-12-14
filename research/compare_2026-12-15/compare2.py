"""Follow-ups: the same table without the day stop; what the day stop did on 11 and 14 Dec; pairs run together at half size."""
import sys, json, itertools, statistics as st; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
F = ["S1_FADE_V2", "S1_FADE_V3", "S1_FADE_V5", "S1_FADE_V4", "S8_ADAPTIVE"]; SH = dict(zip(F, ["V2", "V3", "V5", "V4", "S8"]))
def table(ds):
    res = {d: lib.run(d, F, day_stop=ds) for d in D}
    return res, {s: {d: sum(t.net_pnl for t in res[d] if t.strategy == s) for d in D} for s in F}
on_res, on = table(1000); off_res, off = table(0)
for name, net in (("day stop ON (1,000/lot)", on), ("day stop OFF", off)):
    print(f"\n## {name}"); print("day   " + " ".join(f"{SH[s]:>8s}" for s in F) + "     A=avg(V4,S8)  B=avg(V2,V3,V5)")
    opp = 0
    for d in D:
        A = (net["S1_FADE_V4"][d] + net["S8_ADAPTIVE"][d]) / 2; B = (net["S1_FADE_V2"][d] + net["S1_FADE_V3"][d] + net["S1_FADE_V5"][d]) / 3; opp += A * B < 0
        print(d[5:], " ".join(f"{net[s][d]:+8,.0f}" for s in F), f"   {A:+8,.0f} {B:+8,.0f}", "OPPOSITE" if A * B < 0 else "")
    print("total " + " ".join(f"{sum(net[s].values()):+8,.0f}" for s in F), f"   opposite days: {opp}/10")
    ne = [d for d in D if d not in EXPIRY]
    for a, b in (("S1_FADE_V2", "S1_FADE_V4"), ("S1_FADE_V2", "S8_ADAPTIVE"), ("S1_FADE_V3", "S8_ADAPTIVE"), ("S1_FADE_V4", "S8_ADAPTIVE"), ("S1_FADE_V2", "S1_FADE_V3")):
        print(f"   correlation {SH[a]}-{SH[b]}: all days {st.correlation([net[a][d] for d in D], [net[b][d] for d in D]):+.2f}, non-expiry {st.correlation([net[a][d] for d in ne], [net[b][d] for d in ne]):+.2f}")
for d, s in (("2026-12-11", "S1_FADE_V2"), ("2026-12-11", "S1_FADE_V3"), ("2026-12-14", "S1_FADE_V4"), ("2026-12-14", "S8_ADAPTIVE")):
    print(f"\n## {d[5:]} {SH[s]}: with the day stop | without it")
    for lab, r in (("with", on_res), ("without", off_res)):
        print("  ", lab, " ".join(f"{t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+,.0f};" for t in r[d] if t.strategy == s))
print("\n## A-B (filtered minus unfiltered, day stop on) against the day's NIFTY")
rows = []
for d in D:
    sn = lib.market(d)[0]; mid = [x.spot for x in sn if "10:30" <= x.ts[11:16] <= "14:00"]; sp = [x.spot for x in sn]
    A = (on["S1_FADE_V4"][d] + on["S8_ADAPTIVE"][d]) / 2; B = (on["S1_FADE_V2"][d] + on["S1_FADE_V3"][d] + on["S1_FADE_V5"][d]) / 3
    rows.append((d, A - B, max(mid) - min(mid), abs(mid[-1] - mid[0]), max(sp) - min(sp)))
    print(d[5:], f"A-B {A-B:+8,.0f}  10:30-14:00 range {rows[-1][2]:4.0f}  net move {rows[-1][3]:4.0f}  day range {rows[-1][4]:4.0f}")
ne = [r for r in rows if r[0] not in EXPIRY]
print("correlation of A-B with: 10:30-14:00 range", round(st.correlation([r[1] for r in ne], [r[2] for r in ne]), 2), "| net move", round(st.correlation([r[1] for r in ne], [r[3] for r in ne]), 2), "| day range", round(st.correlation([r[1] for r in ne], [r[4] for r in ne]), 2), "(8 non-expiry days)")
print("\n## two strategies together at HALF size each (5 + 5 lots), day stop on: total, worst day, days up/down")
def show(label, v):
    print(f"   {label:14s} total {sum(v):+9,.0f}  worst day {min(v):+8,.0f}  up/down {sum(x>0 for x in v)}/{sum(x<0 for x in v)}  | " + " ".join(f"{x/1000:+5.1f}" for x in v))
for s in F: show(SH[s] + " alone", [on[s][d] for d in D])
for a, b in itertools.combinations(F, 2): show(f"{SH[a]} + {SH[b]}", [(on[a][d] + on[b][d]) / 2 for d in D])
