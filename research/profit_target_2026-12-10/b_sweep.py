"""
Step 2: is 4.9% the right number, and is "sell everything at the target" the right shape?
Every row is a full engine replay of all 8 days (10 lots), ticks where recorded.
Variants are made by replacing version 5's price-exit function for the run only.
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import *
from app.modules.strategies.engine import _book_sale
from app.modules.strategies.models import TradeStatus

BASE = {ds: all_days(V2, day_stop=ds) for ds in (0, 1000)}

def row(label, per_day, ds):
    base = BASE[ds]; ts = [t for d in DAYS for t in per_day[d]]
    wins = sum(t.net_pnl > 0 for t in ts)
    better = sum(net(per_day[d]) > net(base[d]) + 1 for d in DAYS); worse = sum(net(per_day[d]) < net(base[d]) - 1 for d in DAYS)
    print(f"{label:44s} {total(per_day):+9,.0f} ({total(per_day)-total(base):+8,.0f}) trades {len(ts):3d} win {wins/max(len(ts),1):4.0%} "
          f"worst day {min(net(v) for v in per_day.values()):+8,.0f} | days better/worse than V2 {better}/{worse} | "
          + " ".join(f"{net(per_day[d]):+7,.0f}" for d in DAYS))
    return total(per_day)

def with_exit(fn, **kw):
    """All days of version 5 with `fn(trade, ltp)` as its price exit (None = the built one)."""
    keep = (s1v5.price_exit, s1v5.target_filled)
    if fn is not None:
        s1v5.price_exit = fn; s1v5.target_filled = lambda trade, ltp: False
    try:
        return all_days(V5, **kw)
    finally:
        s1v5.price_exit, s1v5.target_filled = keep

STATE = {}
def half_then(x, rest):
    """Sell half at +x by the resting limit; the other half: rest='run' (v2 exits), 'be' (stop at the buy price), 'trailN' (N% below the best price)."""
    def fn(trade, ltp):
        e = trade.entry_price; lim = s1v5.target_price(e) if abs(x - cfg.S1V5_PROFIT_TARGET_PCT) < 1e-9 else round(e * (1 + x) + 0.049, 1) if False else None
        lim = round(-(-e * (1 + x) // 0.05) * 0.05, 2)
        st = STATE.setdefault(trade.id, {"peak": ltp})
        st["peak"] = max(st["peak"], ltp)
        if trade.status == TradeStatus.OPEN and ltp >= lim + 0.05:
            half = trade.quantity // 2
            trade.realized_pnl = round(trade.realized_pnl + (lim - e) * half, 2)
            _book_sale(trade, lim, half); trade.remaining_qty -= half; trade.status = TradeStatus.PARTIAL
            st["peak"] = ltp
        if trade.status == TradeStatus.PARTIAL:
            if rest == "be" and ltp <= e: return "trailing_stop_exit"
            if rest.startswith("trail") and ltp <= st["peak"] * (1 - float(rest[5:]) / 100): return "trailing_stop_exit"
            if rest == "run" and ltp >= round(e * 1.8, 2): return "t2_full"
        if ltp <= trade.sl_premium: return "sl_premium"
        return None
    return fn

def stop_after(x, kind, y):
    """No target. Once the trade is +x up: kind='be' stop at buy price*(1+y); kind='trail' stop y below the best price."""
    def fn(trade, ltp):
        e = trade.entry_price; st = STATE.setdefault(trade.id, {"peak": ltp, "armed": False})
        st["peak"] = max(st["peak"], ltp)
        if ltp >= e * (1 + x): st["armed"] = True
        if st["armed"]:
            stop = e * (1 + y) if kind == "be" else st["peak"] * (1 - y)
            if ltp <= stop: return "trailing_stop_exit"
        if ltp <= trade.sl_premium: return "sl_premium"
        return None
    return fn

for ds in (0, 1000):
    print(f"\n################ day stop {'OFF' if ds == 0 else '1,000 per lot ON'}: V2 = {total(BASE[ds]):+,.0f} on {count(BASE[ds])} trades, per day "
          + " ".join(f"{net(BASE[ds][d]):+7,.0f}" for d in DAYS))
    print("--- A. sell EVERYTHING at +X% by a resting limit (fills one tick through)")
    res = {}
    for x in (0.015, 0.02, 0.025, 0.03, 0.04, 0.049, 0.06, 0.07, 0.08, 0.10, 0.12, 0.15, 0.20, 0.30):
        pd = all_days(V5, target=x, day_stop=ds); res[x] = pd
        row(f"whole position at +{x:.1%}", pd, ds)
    print("--- A2. fill rule at 4.9%: touch vs one tick through vs two ticks through")
    for th in (0.0, 0.05, 0.10):
        row(f"4.9%, fills when LTP >= limit + {th:.2f}", all_days(V5, target=0.049, through=th, day_stop=ds), ds)
    print("--- A3. leave one day out: pick the best X on the other 7 days, apply it to the day left out")
    lodo = 0
    for d in DAYS:
        best = max(res, key=lambda x: sum(net(res[x][o]) for o in DAYS if o != d)); lodo += net(res[best][d])
        print(f"   {d[5:]}: best X on the other days {best:.1%} -> this day {net(res[best][d]):+8,.0f} (V2 {net(BASE[ds][d]):+8,.0f})")
    print(f"   leave-one-out total {lodo:+,.0f} vs V2 {total(BASE[ds]):+,.0f}")
    print("--- B. sell HALF at +X% by the limit, the other half ...")
    for x in (0.03, 0.049, 0.07, 0.10):
        for rest, lab in (("run", "runs on v2 exits"), ("be", "stop at the buy price"), ("trail5", "trails 5% below best"), ("trail8", "trails 8% below best")):
            STATE.clear(); row(f"half at +{x:.1%}, rest {lab}", with_exit(half_then(x, rest), day_stop=ds), ds)
    print("--- C. NO target; once the trade is +X% up, protect it")
    for x in (0.03, 0.049, 0.07):
        for kind, y, lab in (("be", 0.0, "stop at the buy price"), ("be", 0.01, "stop at buy +1%"), ("be", 0.02, "stop at buy +2%"),
                             ("trail", 0.03, "trail 3% below best"), ("trail", 0.05, "trail 5% below best"), ("trail", 0.08, "trail 8% below best")):
            if kind == "be" and y >= x: continue
            STATE.clear(); row(f"after +{x:.1%}: {lab}", with_exit(stop_after(x, kind, y), day_stop=ds), ds)
    print("--- D. version 4's entry rules + the target")
    v4 = all_days(V4, day_stop=ds); row("V4 as built (no target)", v4, ds)
    for x in (0.03, 0.049, 0.07, 0.10, 0.15):
        row(f"V4 entries + whole position at +{x:.1%}", all_days(V5, target=x, day_stop=ds, v4_entries=True), ds)
