"""
Step 4: the REAL live trades (Dhan fills, 7-10 Dec). For each one: a limit sell at the real average buy
price +4.9% (rounded up to 0.05), resting from the buy. Did the option trade one tick through it before
the real sale? Gross P&L at the real quantity, compared with what was actually booked.
For a position the user sold by hand, the limit is given until the algo's own exit (the paper trade's exit),
because without the hand sale the position would still have been held.
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import *
import bisect, json
from datetime import datetime
LIVE = Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/live")
PAPER = {d: run(d, [V2], day_stop=0) for d in ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10"]}
def algo_exit(day, opened_at):
    """Exit time of the paper trade this live position mirrored (entry within 5 s)."""
    t0 = datetime.fromisoformat(opened_at).timestamp()
    for t in PAPER[day]:
        if abs(datetime.fromisoformat(t.entry_time).timestamp() - t0) <= 5:
            return datetime.fromisoformat(t.exit_time).timestamp()
    return None
def study(x):
    tot_real = tot_tgt = 0; n = hit_n = 0; lines = []
    for day in ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10"]:
        st = json.loads((LIVE / f"state-{day}.json").read_text()); ticks = load_ticks(day)
        d_real = d_tgt = 0
        for p in st["positions"]:
            if not p["bought_qty"]: continue
            buy = p["bought_value"] / p["bought_qty"]; qty = p["bought_qty"]
            real = p["sold_value"] - p["bought_value"] if p["sold_qty"] == qty else None
            if real is None: continue
            t0 = datetime.fromisoformat(p["opened_at"]).timestamp() + 1; t1 = datetime.fromisoformat(p["closed_at"]).timestamp()
            if p["exit_reason"] == "sold_outside":
                t1 = max(t1, algo_exit(day, p["opened_at"]) or t1)
            ts, px = ticks.get(p["security_id"], ([], []))
            a, b = bisect.bisect_left(ts, t0), bisect.bisect_right(ts, t1)
            lim = round(-(-buy * (1 + x) // 0.05) * 0.05, 2)
            first = next((i for i in range(a, b) if px[i] >= lim + 0.05), None)
            best = max(px[a:b]) if b > a else buy
            tgt = (lim - buy) * qty if first is not None else real
            n += 1; hit_n += first is not None; d_real += real; d_tgt += tgt
            lines.append(f"   {day[5:]} {p['opened_at'][11:16]} {p['label'][6:14]:9s} qty {qty:4d} buy {buy:7.2f} best {best/buy-1:+6.1%} real sale {p['exit_reason'][:18]:18s} {real:+9,.0f} | "
                         + (f"limit {lim:.2f} filled after {(ts[first]-t0)/60:4.1f} min -> {tgt:+8,.0f} ({tgt-real:+8,.0f})" if first is not None else "limit not reached: same result"))
        lines.append(f"   {day[5:]} day: real {d_real:+9,.0f} | with the limit {d_tgt:+9,.0f} ({d_tgt-d_real:+8,.0f})")
        tot_real += d_real; tot_tgt += d_tgt
    return n, hit_n, tot_real, tot_tgt, lines
for x in (0.03, 0.049, 0.07, 0.10):
    n, h, r, t, lines = study(x)
    print(f"\nlimit at buy +{x:.1%}: filled in {h} of {n} live trades; real gross {r:+,.0f} -> with the limit {t:+,.0f} ({t-r:+,.0f}), before charges")
    if x == 0.049: print("\n".join(lines))
