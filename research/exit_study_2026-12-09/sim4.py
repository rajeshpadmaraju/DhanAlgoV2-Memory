"""Winner tweaks: when wall collapse fires on a trade that is IN PROFIT, can we sell higher? (37 tick trades, 10 lots)"""
import sys, statistics, io, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import sim3
from sim3 import TICK, DAYS, mkt, net, run3
PICK = dict(max_down=.03, wait=3, c=.01, stop=.05)       # the V3 loser rule

def winner(t, mode, **k):
    """Returns (fill, why, dt) for a trade that is winning at the wall-collapse signal, else None."""
    e, h, x = t["entry"], t["hold"], t["exit"]
    if t["reason"] != "wall_collapse_exit" or x < e: return None
    sig = None; peak = None; half = None
    for dt, px in t["path"]:
        if dt < h: continue
        if sig is None:
            sig = px; peak = px; continue
        el = dt - h; peak = max(peak, px)
        if mode == "trail":            # keep it, sell when it falls g below the best price since the signal
            if px <= peak * (1 - k["g"]): return mkt(px), "trail", dt
            if el >= k["X"] * 60: return mkt(px), "time", dt
        elif mode == "limit":          # rest a limit r above the signal price; stop z below; max X min
            lim = sig * (1 + k["r"])
            if px >= lim + 0.05: return round(lim, 2), "limit", dt
            if px <= sig * (1 - k["z"]): return mkt(px), "stop", dt
            if el >= k["X"] * 60: return mkt(px), "time", dt
        elif mode == "floor":          # keep it while it stays above a floor z below the signal price, max X min
            if px <= sig * (1 - k["z"]): return mkt(px), "floor", dt
            if el >= k["X"] * 60: return mkt(px), "time", dt
    return None

def ev(mode=None, half=False, loser_rule=True, trades=TICK, **k):
    per = {}; rows = []
    for t in trades:
        n0 = None
        w = winner(t, mode, **k) if mode else None
        if w is not None:
            n = net(t, w[0])
            if half: n = (n + t["net"]) / 2            # half sold at the signal as now, half by the rule
            why = w[1]
        elif loser_rule:
            f, why, dt, same = run3(t, **PICK); n = t["net"] if same else net(t, f)
        else:
            n, why = t["net"], "as_now"
        per[t["day"]] = per.get(t["day"], 0) + n; rows.append((t, n, why))
    return sum(per.values()), per, rows

V2 = sum(t["net"] for t in TICK)
V3, V3P, _ = ev()
print(f"V2 {V2:+,.0f} | V3 (loser rule only) {V3:+,.0f} | winners at the signal: {sum(1 for t in TICK if t['reason']=='wall_collapse_exit' and t['exit']>=t['entry'])} of {len(TICK)} trades")
def line(label, **kw):
    tot, per, rows = ev(**kw)
    why = {}
    for r in rows:
        if r[2] in ("trail","time","limit","stop","floor"): why[r[2]] = why.get(r[2], 0) + 1
    return tot - V3, (f"{label:38s} {tot:+9,.0f} (vs V3 {tot-V3:+8,.0f}) days +/-: {sum(per[d]>V3P[d]+1 for d in DAYS)}/{sum(per[d]<V3P[d]-1 for d in DAYS)} | "
                      + " ".join(f"{d[8:]}:{per[d]-V3P[d]:+7,.0f}" for d in DAYS) + " | " + " ".join(f"{a}:{b}" for a, b in why.items()))
fams = {
 "W1 trail g from the best price, max X min": [(f"trail {g:.0%} max {X}m", dict(mode="trail", g=g, X=X)) for g in (.01,.02,.03,.05,.08) for X in (1,2,3,5,10)],
 "W2 limit r above the signal price, stop z below, max X min": [(f"limit +{r:.0%} stop {z:.0%} max {X}m", dict(mode="limit", r=r, z=z, X=X)) for r in (.01,.02,.03,.05) for z in (.01,.02,.03,.05) for X in (2,3,5,10)],
 "W3 just hold X min more unless it falls z": [(f"hold {X}m floor {z:.0%}", dict(mode="floor", z=z, X=X)) for z in (.01,.02,.03,.05) for X in (1,2,3,5,10)],
 "W4 sell HALF at the signal, trail the rest": [(f"half + trail {g:.0%} max {X}m", dict(mode="trail", g=g, X=X, half=True)) for g in (.02,.03,.05,.08) for X in (2,3,5,10)],
}
best = {}
for name, items in fams.items():
    res = sorted((line(l, **kw) + (l, kw) for l, kw in items), key=lambda r: -r[0]); d = [r[0] for r in res]
    print(f"\n== {name}: {sum(x>0 for x in d)}/{len(d)} settings beat V3; median {statistics.median(d):+,.0f}; worst {min(d):+,.0f}")
    for r in res[:4]: print("  ", r[1])
    print("   worst:", res[-1][1])
    best[name] = items
# by parameter for W1 / W2
items = fams["W1 trail g from the best price, max X min"]
print("\nW1 median by max minutes:", {X: round(statistics.median(line(l, **k)[0] for l, k in items if k["X"]==X)) for X in (1,2,3,5,10)},
      "| by gap:", {g: round(statistics.median(line(l, **k)[0] for l, k in items if k["g"]==g)) for g in (.01,.02,.03,.05,.08)})
items = fams["W2 limit r above the signal price, stop z below, max X min"]
print("W2 median by limit:", {r: round(statistics.median(line(l, **k)[0] for l, k in items if k["r"]==r)) for r in (.01,.02,.03,.05)},
      "| by stop:", {z: round(statistics.median(line(l, **k)[0] for l, k in items if k["z"]==z)) for z in (.01,.02,.03,.05)},
      "| by max min:", {X: round(statistics.median(line(l, **k)[0] for l, k in items if k["X"]==X)) for X in (2,3,5,10)})
# leave-one-day-out over all winner settings
allitems = [x for v in fams.values() for x in v]
print("\nLeave-one-day-out over all winner settings:")
oos = 0
for day in DAYS:
    tr_ = [t for t in TICK if t["day"] != day]; te = [t for t in TICK if t["day"] == day]
    b = max(allitems, key=lambda it: ev(trades=tr_, **it[1])[0])
    dlt = ev(trades=te, **b[1])[0] - ev(trades=te)[0]; oos += dlt
    print(f"   {day[8:]}: picks '{b[0]}' -> {dlt:+,.0f}")
print(f"   out-of-sample total vs V3: {oos:+,.0f}")
# trade by trade for one middle-of-the-road setting
print("\nTrade by trade, 'trail 3% max 3m' on winners at the signal:")
tot, per, rows = ev(mode="trail", g=.03, X=3)
for t, n, why in rows:
    if why in ("trail", "time"):
        print(f'   {t["day"][8:]} {t["entry_time"][11:16]} {int(t["strike"])}{t["opt"]} entry {t["entry"]:.2f} sold now {t["exit"]:.2f} ({t["net"]:+,.0f}) -> {why} ({n:+,.0f}) change {n-t["net"]:+,.0f}')
