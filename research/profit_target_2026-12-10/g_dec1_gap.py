"""
How much of the expiry results rests on the gap at the end of the 1 Dec recording?
The last S7 / S8 trade of 1 Dec (25900 CE bought 12:05:48) was sold on the file's LAST snapshot, 12:17:15,
87 s after its 10-minute cap, after gaps of 317 s and 157 s; the option printed 77.95 at 12:14:38 and 135.65 at 12:17:15.
Bound: replay 1 Dec without that last snapshot and sell the still-open trade at the 12:14:38 price (market fill).
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/adaptive_2026-12-10"); sys.path.insert(0, __file__.rsplit("/", 1)[0])
from s8_backtest import *
import lib
from app.modules.strategies.charges import compute_charges
D = "2026-12-01"
snaps, candles, vix = market(D)
print("last snapshots of 1 Dec:", [(s.ts[11:19], s.points[25900.0].ce_ltp) for s in snaps[-4:]])

def bound(strategy):
    full = [t for t in run(D, [strategy], day_stop=1000) if t.strategy == strategy]
    keep = lib._md[D]; lib._md[D] = (snaps[:-1], candles, vix)
    try:
        cut = [t for t in run(D, [strategy], day_stop=1000) if t.strategy == strategy]
        still_open = OPEN.get("trades", [])
    finally:
        lib._md[D] = keep
    return full, cut

# the harness returns only closed trades: capture the open ones too
OPEN = {}
_orig = lib._run
async def _run_keep_open(day, strategies):
    from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine
    s, c, v = market(day)
    store = InMemoryStrategyStore(); eng = ReplayEngine(store, c, v, strategies)
    eng.context = MarketContext(); eng.context.days = {k: copy.deepcopy(x) for k, x in PRIMED.days.items() if k < day}
    for snap in s:
        await eng.process_snapshot(snap, datetime.fromisoformat(snap.ts))
    OPEN["trades"] = list(eng.open_trades); OPEN["last"] = s[-1]
    return sorted(store.closed, key=lambda t: t.entry_time)
lib._run = _run_keep_open

for strategy in ("S7_EXPIRY_SCALP", "S8_ADAPTIVE"):
    full = [t for t in run(D, [strategy], day_stop=1000) if t.strategy == strategy]
    keep = lib._md[D]; lib._md[D] = (snaps[:-1], candles, vix)
    try:
        cut = [t for t in run(D, [strategy], day_stop=1000) if t.strategy == strategy]
        left = [t for t in OPEN["trades"] if t.strategy == strategy]; last = OPEN["last"]
    finally:
        lib._md[D] = keep
    extra = 0.0
    for t in left:
        ltp = last.points[t.strike].ce_ltp if t.option_type.value == "CE" else last.points[t.strike].pe_ltp
        fill = round(ltp * (1 - 0.005), 2)        # market sale, no bid in this recording
        gross = (fill - t.entry_price) * t.quantity
        ch = compute_charges(t.entry_price * t.quantity, fill * t.quantity, 2)["total"]
        extra += gross - ch
        print(f"   {strategy}: open at the cut: {t.entry_time[11:19]} {t.strike:.0f}{t.option_type.value} {t.lots} lots bought {t.entry_price}, "
              f"held {(datetime.fromisoformat(last.ts) - datetime.fromisoformat(t.entry_time)).total_seconds()/60:.1f} min, sold at {fill} -> {gross - ch:+,.0f}")
    print(f"{strategy} on 1 Dec: as replayed {net(full):+,.0f} ({len(full)} trades) | sold at the 12:14:38 price instead {net(cut) + extra:+,.0f} | difference {net(cut) + extra - net(full):+,.0f}\n")
