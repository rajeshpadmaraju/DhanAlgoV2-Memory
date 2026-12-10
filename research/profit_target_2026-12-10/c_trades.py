"""
Step 3: version 2's own 52 trades, one by one. Did each reach buy price +4.9% (one tick through) before
version 2 sold, and what did version 2 make of it? Pure exit effect: same entries, no drift.
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import *
import bisect, statistics
from datetime import datetime
from app.modules.strategies.charges import compute_charges
import json

def path(day, t):
    """(seconds since entry, LTP) of the trade's contract from entry to 15:00: ticks, or the 30s snapshots on 1-2 Dec."""
    t0 = datetime.fromisoformat(t.entry_time).timestamp()
    end = datetime.fromisoformat(t.entry_time[:11] + "15:00:00" + t.entry_time[19:]).timestamp()
    tk = load_ticks(day).get(t.security_id)
    if tk:
        a, b = bisect.bisect_left(tk[0], t0), bisect.bisect_right(tk[0], end)
        return [(tk[0][i] - t0, tk[1][i]) for i in range(a, b)], "ticks"
    out = []
    for s in market(day)[0]:
        ts = datetime.fromisoformat(s.ts).timestamp()
        p = s.points.get(t.strike)
        if p and t0 <= ts <= end:
            out.append((ts - t0, p.ce_ltp if t.option_type.value == "CE" else p.pe_ltp))
    return out, "30s"

def net_at(t, price):
    gross = (price - t.entry_price) * t.quantity
    ch = compute_charges(t.entry_price * t.quantity, price * t.quantity, 2)["total"]
    return gross - ch

v2 = all_days(V2, day_stop=0)
rows = []
for d in DAYS:
    for t in v2[d]:
        p, src = path(d, t)
        hold = datetime.fromisoformat(t.exit_time).timestamp() - datetime.fromisoformat(t.entry_time).timestamp()
        inside = [(dt, px) for dt, px in p if dt <= hold]
        mfe = max(px for _, px in inside) / t.entry_price - 1
        rows.append(dict(day=d, t=t, p=p, hold=hold, mfe=mfe, src=src, inside=inside))
print(f"version 2: {len(rows)} trades, net {sum(r['t'].net_pnl for r in rows):+,.0f}")
mf = sorted(r["mfe"] for r in rows)
print("best point of each trade (before v2 sold), % above the buy price:")
print("   median %+.1f%% | quarter of trades below %+.1f%% | quarter above %+.1f%% | top 10%% above %+.1f%%" % (
    statistics.median(mf) * 100, mf[len(mf) // 4] * 100, mf[3 * len(mf) // 4] * 100, mf[int(len(mf) * 0.9)] * 100))
print("   share of trades whose best point was at least: " + "  ".join(f"+{x:.0%}: {sum(m >= x for m in mf)}/{len(mf)}" for x in (0.02, 0.03, 0.049, 0.07, 0.10, 0.15, 0.20)))

def study(x, show=False):
    hit = []; miss = []
    for r in rows:
        t = r["t"]; lim = round(-(-t.entry_price * (1 + x) // 0.05) * 0.05, 2)
        first = next(((dt, px) for dt, px in r["inside"] if px >= lim + 0.05), None)
        if first:
            after = [px for dt, px in r["inside"] if dt >= first[0]]
            hit.append(dict(r, lim=lim, when=first[0], tnet=net_at(t, lim), later_best=max(after) / t.entry_price - 1))
        else:
            miss.append(r)
    saved = [h for h in hit if h["t"].net_pnl <= 0]
    small = [h for h in hit if 0 < h["t"].net_pnl <= h["tnet"]]
    cut = [h for h in hit if h["t"].net_pnl > h["tnet"]]
    gain = sum(h["tnet"] - h["t"].net_pnl for h in hit)
    print(f"\ntarget +{x:.1%}: reached in {len(hit)} of {len(rows)} trades ({len(hit)/len(rows):.0%}); pure exit effect on the same trades {gain:+,.0f}")
    print(f"   {len(saved):2d} reached it and then ended as a LOSS in v2      -> target gains {sum(h['tnet']-h['t'].net_pnl for h in saved):+9,.0f}")
    print(f"   {len(small):2d} reached it, v2 sold lower but still in profit   -> target gains {sum(h['tnet']-h['t'].net_pnl for h in small):+9,.0f}")
    print(f"   {len(cut):2d} reached it and v2 sold HIGHER (winners cut)      -> target loses {sum(h['tnet']-h['t'].net_pnl for h in cut):+9,.0f}")
    print(f"   {len(miss):2d} never reached it: v2 result unchanged {sum(m['t'].net_pnl for m in miss):+9,.0f} ({sum(m['t'].net_pnl > 0 for m in miss)} small winners, {sum(m['t'].net_pnl <= 0 for m in miss)} losers, avg {statistics.mean(m['t'].net_pnl for m in miss):+,.0f})")
    if hit:
        w = sorted(h["when"] for h in hit)
        print(f"   time from buy to the target: median {statistics.median(w)/60:.1f} min, fastest {w[0]:.0f}s, slowest {w[-1]/60:.1f} min; within 2 min {sum(x_ <= 120 for x_ in w)}, within 5 min {sum(x_ <= 300 for x_ in w)}")
    if show:
        print("   trade by trade (same entries as v2):")
        for r in rows:
            t = r["t"]; h = next((h for h in hit if h["t"] is t), None)
            line = f"   {r['day'][5:]} {t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} buy {t.entry_price:7.2f} best {r['mfe']:+6.1%} v2 {t.exit_reason[:13]:13s} {t.net_pnl:+8,.0f}"
            if h: line += f" | target {h['lim']:.2f} hit after {h['when']/60:4.1f} min -> {h['tnet']:+7,.0f} ({h['tnet']-t.net_pnl:+8,.0f}); later best {h['later_best']:+.1%}"
            else: line += " | target not reached"
            print(line + ("" if r["src"] == "ticks" else "  [30s data]"))
    return gain
for x in (0.03, 0.049, 0.07, 0.10, 0.15):
    study(x, show=(x == 0.049))
