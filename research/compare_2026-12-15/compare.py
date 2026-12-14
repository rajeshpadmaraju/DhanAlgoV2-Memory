"""S1...S8 day by day on the 10 recorded days (10 lots, day stop 1,000/lot; S7 2,000): do V4/S8 and V2/V3/V5 move opposite ways, and which trades cause it?"""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
import statistics as st, itertools
IDS = ["S1_FADE", "S1_FADE_V2", "S1_FADE_V3", "S1_FADE_V4", "S1_FADE_V5", "S2_BREAKOUT", "S3_PCR_SCALP", "S4_OI_BUILDUP", "S6_IC_STRANGLE", "S7_EXPIRY_SCALP", "S8_ADAPTIVE"]
SH = {"S1_FADE": "S1", "S1_FADE_V2": "V2", "S1_FADE_V3": "V3", "S1_FADE_V4": "V4", "S1_FADE_V5": "V5", "S2_BREAKOUT": "S2", "S3_PCR_SCALP": "S3", "S4_OI_BUILDUP": "S4", "S6_IC_STRANGLE": "S6", "S7_EXPIRY_SCALP": "S7", "S8_ADAPTIVE": "S8"}
res = {d: lib.run(d, IDS, day_stop=1000) for d in D}
net = {s: {d: sum(t.net_pnl for t in res[d] if t.strategy == s) for d in D} for s in IDS}
cnt = {s: {d: sum(1 for t in res[d] if t.strategy == s) for d in D} for s in IDS}
print("## net per day"); print("day   " + " ".join(f"{SH[s]:>8s}" for s in IDS) + "   NIFTY: open, high-low range, range 10:30-14:00, close-open")
for d in D:
    sn = lib.market(d)[0]; sp = [x.spot for x in sn]; mid = [x.spot for x in sn if "10:30" <= x.ts[11:16] <= "14:00"]
    print(d[5:], " ".join(f"{net[s][d]:+8,.0f}" for s in IDS), f"  {sp[0]:.0f} {max(sp)-min(sp):4.0f} {max(mid)-min(mid) if mid else 0:4.0f} {sp[-1]-sp[0]:+5.0f}  {sn[0].ts[11:16]}-{sn[-1].ts[11:16]}")
print("total " + " ".join(f"{sum(net[s].values()):+8,.0f}" for s in IDS)); print("trades" + " ".join(f"{sum(cnt[s].values()):8d}" for s in IDS))
F = ["S1_FADE", "S1_FADE_V2", "S1_FADE_V3", "S1_FADE_V5", "S1_FADE_V4", "S8_ADAPTIVE"]
def corr(a, b, days):
    x = [net[a][d] for d in days]; y = [net[b][d] for d in days]
    return st.correlation(x, y) if len(set(x)) > 1 and len(set(y)) > 1 else float("nan")
for label, days in (("all 10 days", D), ("8 non-expiry days", [d for d in D if d not in EXPIRY])):
    print(f"\n## correlation of daily net, {label}"); print("      " + " ".join(f"{SH[s]:>6s}" for s in F))
    for a in F: print(f"{SH[a]:>5s} " + " ".join(f"{corr(a, b, days):+6.2f}" for b in F))
print("\n## group A = V4 + S8 (filtered), group B = V2 + V3 + V5 (unfiltered): average per strategy")
for d in D:
    A = (net["S1_FADE_V4"][d] + net["S8_ADAPTIVE"][d]) / 2; B = (net["S1_FADE_V2"][d] + net["S1_FADE_V3"][d] + net["S1_FADE_V5"][d]) / 3
    print(d[5:], f"A {A:+8,.0f}  B {B:+8,.0f}  A-B {A-B:+8,.0f}  ", "OPPOSITE" if A * B < 0 else ("both up" if A > 0 and B > 0 else "both down" if A < 0 and B < 0 else "one flat"), "(expiry)" if d in EXPIRY else "")
# ── which trades make the difference: V2 against V4, V2 against S8 (fade trades only) ──
def key(t): return (t.entry_time[:16], t.strike, t.option_type.value)
def near(t, others, mins=3):   # same option bought within a few minutes
    from datetime import datetime
    a = datetime.fromisoformat(t.entry_time)
    return [o for o in others if o.strike == t.strike and o.option_type == t.option_type and abs((datetime.fromisoformat(o.entry_time) - a).total_seconds()) <= mins * 60]
for other in ("S1_FADE_V4", "S8_ADAPTIVE"):
    print(f"\n## V2 against {SH[other]}: shared trades (same option within 3 min), V2 only, {SH[other]} only")
    tot = dict(sh2=0, sho=0, only2=0, onlyo=0, n_sh=0, n2=0, no=0, w2=0, wo=0)
    for d in D:
        a = [t for t in res[d] if t.strategy == "S1_FADE_V2"]; o = [t for t in res[d] if t.strategy == other and "MOMO" not in t.signal_type]
        sh = [(t, near(t, o)[0]) for t in a if near(t, o)]; only2 = [t for t in a if not near(t, o)]; onlyo = [t for t in o if not near(t, a)]
        print(d[5:], f"shared {len(sh)}: V2 {sum(x.net_pnl for x, _ in sh):+8,.0f} / {SH[other]} {sum(y.net_pnl for _, y in sh):+8,.0f} | V2 only {len(only2)}: {sum(t.net_pnl for t in only2):+8,.0f} | {SH[other]} only {len(onlyo)}: {sum(t.net_pnl for t in onlyo):+8,.0f}")
        for t in only2: print(f"        V2 only  {t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+8,.0f} {t.exit_reason}")
        for t in onlyo: print(f"        {SH[other]} only  {t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+8,.0f} {t.exit_reason} {t.signal_type}")
        tot["sh2"] += sum(x.net_pnl for x, _ in sh); tot["sho"] += sum(y.net_pnl for _, y in sh); tot["only2"] += sum(t.net_pnl for t in only2); tot["onlyo"] += sum(t.net_pnl for t in onlyo)
        tot["n_sh"] += len(sh); tot["n2"] += len(only2); tot["no"] += len(onlyo); tot["w2"] += sum(t.net_pnl > 0 for t in only2); tot["wo"] += sum(t.net_pnl > 0 for t in onlyo)
    print("TOTAL", {k: round(v) for k, v in tot.items()})
# ── why V4/S8 skipped V2's trades: replay V4's and S8's own block reason at V2's entry ──
import json
json.dump({s: net[s] for s in IDS}, open(__file__.rsplit("/", 1)[0] + "/daily_net.json", "w"), indent=1)
