import sys, statistics, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sim
from sim import TICK, ALL, DAYS, mkt, net

def run2(t, mode="exit", lose_wait=3, lose_lim="entry", lose_c=0.01, lose_stop=0.05,
         win_gap=None, win_extra=10, through=0.05):
    """Baseline until the wall-collapse signal. Then:
       losing trade: wait up to lose_wait min for a bounce (limit at entry*(1+c) or signal*(1+c)), stop below the signal price;
       winning trade: optionally keep it with a trailing stop (win_gap from the peak after the signal) for win_extra min."""
    e, h, x = t["entry"], t["hold"], t["exit"]
    if t["reason"] != "wall_collapse_exit" or mode == "exit":
        return x, t["reason"], h, True
    sig = None; peak = None
    for dt, px in t["path"]:
        if dt < h: continue
        if sig is None:
            sig = px; peak = px
            losing = x < e
            if losing and lose_wait is None: return x, t["reason"], h, True
            if not losing and win_gap is None: return x, t["reason"], h, True
            lim = (e if lose_lim == "entry" else sig) * (1 + lose_c)
            continue
        if losing:
            if px >= lim + through: return round(lim, 2), "bounce_limit", dt, False
            if px <= sig * (1 - lose_stop): return mkt(px), "wait_stop", dt, False
            if dt >= h + lose_wait * 60: return mkt(px), "wait_timeout", dt, False
        else:
            peak = max(peak, px)
            if px <= peak * (1 - win_gap): return mkt(px), "win_trail", dt, False
            if dt >= h + win_extra * 60: return mkt(px), "win_timeout", dt, False
    return x, t["reason"], h, True

def ev(trades, **kw):
    per = {}; rows = []
    for t in trades:
        fill, why, dt, same = run2(t, **kw)
        n = t["net"] if same else net(t, fill)
        per[t["day"]] = per.get(t["day"], 0) + n; rows.append((t, fill, why, dt, n))
    return sum(per.values()), per, rows

B, BP, BR = ev(TICK)
print(f"BASELINE (37 tick trades): {B:+,.0f} | " + " ".join(f"{d[8:]}:{v:+,.0f}" for d, v in sorted(BP.items())))
def show(label, kw, trades=TICK, base=None):
    tot, per, rows = ev(trades, **kw); bt, bp, _ = ev(trades)
    why = {}
    for r in rows: why[r[2]] = why.get(r[2], 0) + 1
    return tot - bt, (f"{label:44s} {tot:+9,.0f} ({tot-bt:+8,.0f}) better/worse days {sum(per[d]>bp[d]+1 for d in per)}/{sum(per[d]<bp[d]-1 for d in per)} | "
        + " ".join(f"{d[8:]}:{per[d]-bp[d]:+7,.0f}" for d in sorted(per)) + " | " + " ".join(f"{k}:{v}" for k, v in why.items() if k not in ("wall_collapse_exit","t2_full","sl_premium")) + f" | worst {min(r[4] for r in rows):+,.0f}")

print("\n== H1: losing at the signal -> limit at ENTRY+c")
grid = [(f"wait {W}m entry+{c:.1%} stop {z:.0%}", dict(mode="x", lose_wait=W, lose_lim="entry", lose_c=c, lose_stop=z))
        for W in (1,2,3,4,5,7,10) for c in (.003,.01,.02) for z in (.03,.05,.08,.12)]
res = sorted((show(l, k) for l, k in grid), key=lambda r: -r[0]); d = [r[0] for r in res]
print(f"{sum(x>0 for x in d)}/{len(d)} settings better; median {statistics.median(d):+,.0f}")
for r in res[:6]: print("  ", r[1])
print("   by wait time (median over c, stop):", {W: round(statistics.median(show('',k)[0] for l,k in grid if k['lose_wait']==W)) for W in (1,2,3,4,5,7,10)})
print("   by stop (median):", {z: round(statistics.median(show('',k)[0] for l,k in grid if k['lose_stop']==z)) for z in (.03,.05,.08,.12)})
print("   by c (median):", {c: round(statistics.median(show('',k)[0] for l,k in grid if k['lose_c']==c)) for c in (.003,.01,.02)})

print("\n== H2: losing at the signal -> limit at SIGNAL price + r (sell any bounce)")
grid2 = [(f"wait {W}m signal+{c:.0%} stop {z:.0%}", dict(mode="x", lose_wait=W, lose_lim="signal", lose_c=c, lose_stop=z))
        for W in (1,2,3,5,10) for c in (.01,.02,.03,.05) for z in (.03,.05,.08)]
res2 = sorted((show(l, k) for l, k in grid2), key=lambda r: -r[0]); d = [r[0] for r in res2]
print(f"{sum(x>0 for x in d)}/{len(d)} settings better; median {statistics.median(d):+,.0f}")
for r in res2[:5]: print("  ", r[1])
print("   by wait (median):", {W: round(statistics.median(show('',k)[0] for l,k in grid2 if k['lose_wait']==W)) for W in (1,2,3,5,10)})

print("\n== J: WINNING at the signal -> keep it with a trailing stop")
grid3 = [(f"win trail {g:.0%} for {X}m", dict(mode="x", lose_wait=None, win_gap=g, win_extra=X)) for g in (.02,.03,.05,.08) for X in (3,5,10,15,30)]
res3 = sorted((show(l, k) for l, k in grid3), key=lambda r: -r[0]); d = [r[0] for r in res3]
print(f"{sum(x>0 for x in d)}/{len(d)} settings better; median {statistics.median(d):+,.0f}")
for r in res3[:5]: print("  ", r[1])
print("   worst:", res3[-1][1])

# Leave-one-day-out for H1: pick the best setting on 4 days, apply to the 5th
print("\n== Leave-one-day-out (H1 grid): tune on 4 days, test on the 5th")
tot_oos = 0
for d in DAYS:
    train = [t for t in TICK if t["day"] != d]; test = [t for t in TICK if t["day"] == d]
    best = max(grid, key=lambda g: ev(train, **g[1])[0])
    delta = ev(test, **best[1])[0] - ev(test)[0]; tot_oos += delta
    print(f"   test {d[8:]}: chosen '{best[0]}' -> {delta:+,.0f} on the unseen day")
print(f"   out-of-sample total: {tot_oos:+,.0f}")

print("\n== 1-2 Dec (not tick data, 30s snapshots, 8 trades) with the top H1 settings")
OLD = [t for t in ALL if t["src"] != "ticks"]
for l, k in [g for g in grid if g[0] in (res[0][1][:len(g[0])].strip(), ) ] + [grid[[g[0] for g in grid].index("wait 3m entry+1.0% stop 5%")], grid[[g[0] for g in grid].index("wait 2m entry+1.0% stop 5%")], grid[[g[0] for g in grid].index("wait 5m entry+1.0% stop 5%")]]:
    print("  ", show(l, k, OLD)[1])

print("\n== Trade by trade: 'wait 3m entry+1.0% stop 5%' on losing wall-collapse exits")
tot, per, rows = ev(TICK, mode="x", lose_wait=3, lose_lim="entry", lose_c=0.01, lose_stop=0.05)
for (t, fill, why, dt, n), b in zip(rows, BR):
    if abs(n - b[4]) > 1:
        print(f'   {t["day"][8:]} {t["entry_time"][11:16]} {int(t["strike"])}{t["opt"]} entry {t["entry"]:.2f} signal-exit {t["exit"]:.2f} ({b[4]:+,.0f}) -> {why} @ {fill:.2f} after {(dt-t["hold"]):.0f}s ({n:+,.0f}) change {n-b[4]:+,.0f}')
