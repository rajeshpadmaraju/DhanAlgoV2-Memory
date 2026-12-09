"""Exit-rule simulator on the tick path of each S1_FADE_V2 trade (entries fixed)."""
import pickle, sys, itertools, statistics
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
from app.modules.strategies.charges import compute_charges
ALL = pickle.load(open(Path(__file__).parent / "paths.pkl", "rb"))
TICK = [t for t in ALL if t["src"] == "ticks"]
DAYS = sorted({t["day"] for t in TICK})

def mkt(px): return round(px * 0.995 - 0.10, 2)          # market sell: just under LTP, 0.5% slippage
def net(t, fill):
    bv, sv = t["entry"] * t["qty"], fill * t["qty"]
    return sv - bv - compute_charges(bv, sv, 2)["total"]

def run(t, target=None, stop=None, be_down=None, be_min=None, be_c=0.003, trail=None, tstop=None,
        cut=None, wc="exit", wc_c=0.003, wc_stop=0.05, wc_wait=10, wc_only_losing=True, max_hold=None, through=0.05):
    """Returns (fill price, reason, seconds held)."""
    e, h, x = t["entry"], t["hold"], t["exit"]
    peak = e; be_on = False; trail_on = False
    limit = e * (1 + target) if target is not None else None
    waiting = None            # wall-collapse "wait for the bounce" state: (limit, stop, deadline)
    last = (0.0, e)
    for dt, px in t["path"]:
        last = (dt, px)
        if waiting is None and dt >= h and wc != "ignore":
            # the wall-collapse (or other baseline) exit fires here
            if wc == "exit" or t["reason"] != "wall_collapse_exit" or (wc_only_losing and x >= e):
                return x, t["reason"], h
            # px at the signal ~ LTP; wait for a bounce to entry*(1+wc_c)
            waiting = (e * (1 + wc_c), px * (1 - wc_stop), h + wc_wait * 60)
        if waiting is not None:
            lim, st, dl = waiting
            if px >= lim + through: return round(lim, 2), "wc_bounce_limit", dt
            if px <= st: return mkt(px), "wc_wait_stop", dt
            if dt >= dl: return mkt(px), "wc_wait_timeout", dt
            continue
        peak = max(peak, px)
        if limit is not None and px >= limit + through: return round(limit, 2), "target", dt
        if stop is not None and px <= e * (1 - stop): return mkt(px), "stop", dt
        if be_down is not None and not be_on and px <= e * (1 - be_down): be_on = True
        if be_min is not None and not be_on and dt >= be_min * 60 and px < e: be_on = True
        if be_on and px >= e * (1 + be_c) + through: return round(e * (1 + be_c), 2), "breakeven_limit", dt
        if trail is not None:
            arm, gap = trail
            if peak >= e * (1 + arm) and px <= peak * (1 - gap): return mkt(px), "trail", dt
        if tstop is not None and dt >= tstop * 60: return mkt(px), "time", dt
        if cut is not None and dt >= cut[0] * 60 and dt < cut[0] * 60 + 30 and px <= e * (1 - cut[1]): return mkt(px), "early_cut", dt
        if max_hold is not None and dt >= max_hold * 60: return mkt(px), "max_hold", dt
        if wc == "ignore" and px <= e * 0.70: return mkt(px), "sl30", dt
    return mkt(last[1]), "eod", last[0]

def evaluate(trades=TICK, **kw):
    per = {}; rows = []
    for t in trades:
        fill, why, dt = run(t, **kw)
        n = net(t, fill)
        per[t["day"]] = per.get(t["day"], 0) + n
        rows.append((t, fill, why, dt, n))
    return sum(per.values()), per, rows

BASE, BASE_DAY, BASE_ROWS = evaluate()
def line(label, kw, trades=TICK):
    tot, per, rows = evaluate(trades, **kw)
    b_tot, b_per, _ = evaluate(trades)
    days = sorted(per)
    better = sum(1 for d in days if per[d] > b_per[d] + 1); worse = sum(1 for d in days if per[d] < b_per[d] - 1)
    wins = sum(1 for r in rows if r[4] > 0)
    changed = sum(1 for r, b in zip(rows, evaluate(trades)[2]) if abs(r[4] - b[4]) > 1)
    return (tot - b_tot, f'{label:42s} net {tot:+9,.0f}  vs now {tot-b_tot:+9,.0f} | days better {better} worse {worse} | wins {wins}/{len(rows)} | changed {changed} | '
            + " ".join(f'{d[8:]}:{per[d]-b_per[d]:+7,.0f}' for d in days) + f' | worst trade {min(r[4] for r in rows):+,.0f}')

if __name__ == "__main__":
    print(f"BASELINE (as traded, {len(TICK)} trades, 10 lots): net {BASE:+,.0f} | " + " ".join(f"{d[8:]}:{v:+,.0f}" for d, v in sorted(BASE_DAY.items())))
    fam = {}
    fam["A target +x% (full exit)"] = [(f"target {x:.0%}", dict(target=x)) for x in (.02,.03,.04,.05,.06,.08,.10,.12,.15,.20)]
    fam["B stop -x%"] = [(f"stop {x:.0%}", dict(stop=x)) for x in (.02,.03,.04,.05,.06,.08,.10,.12,.15,.20)]
    fam["C after being d% down: limit at entry+c (bounce-back exit)"] = [(f"down {d:.0%} -> limit entry+{c:.1%}", dict(be_down=d, be_c=c))
        for d in (.01,.02,.03,.05,.08) for c in (.003,.01,.02,.03)]
    fam["D negative after n min: limit at entry+c (user's idea)"] = [(f"neg after {n}m -> limit entry+{c:.1%}", dict(be_min=n, be_c=c))
        for n in (1,2,3,5) for c in (.003,.01,.02)]
    fam["E trailing (arm a, gap g)"] = [(f"trail arm {a:.0%} gap {g:.0%}", dict(trail=(a,g))) for a in (.03,.05,.08,.10) for g in (.02,.03,.05)]
    fam["F time stop n min"] = [(f"time {n}m", dict(tstop=n)) for n in (2,3,5,8,10,15)]
    fam["G early cut: at n min if x% down"] = [(f"cut at {n}m if -{x:.0%}", dict(cut=(n,x))) for n in (1,2,3) for x in (.01,.02,.03)]
    fam["H at wall-collapse while LOSING: wait for bounce to entry+c (stop z below signal px, max W min)"] = [
        (f"wait {W}m, limit entry+{c:.1%}, stop {z:.0%}", dict(wc="wait", wc_c=c, wc_stop=z, wc_wait=W))
        for W in (3,5,10,15) for c in (.003,.01) for z in (.03,.05,.08)]
    fam["I ignore wall-collapse: target/stop/max-hold only"] = [
        (f"no-WC target {tg:.0%} stop {st:.0%} max {M}m", dict(wc="ignore", target=tg, stop=st, max_hold=M))
        for tg in (.05,.08,.10,.15) for st in (.05,.08,.10,.15) for M in (10,15,30)]
    for name, items in fam.items():
        res = sorted((line(l, kw) for l, kw in items), key=lambda r: -r[0])
        deltas = [r[0] for r in res]
        print(f"\n== {name}: {sum(1 for d in deltas if d>0)}/{len(deltas)} settings beat today's rule; median {statistics.median(deltas):+,.0f}")
        for r in res[:4]: print("  ", r[1])
        print("   ...worst:", res[-1][1])
