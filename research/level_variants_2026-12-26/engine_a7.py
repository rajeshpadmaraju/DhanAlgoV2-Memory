"""The BUILT A7 (app/modules/strategies/a_levels.py) through the real engine on 2025-2026, against the
research version (entries_exits.py). Same method as pdh_pdl_2026-12-22/engine_history.py."""
import asyncio, os, sys, pickle
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "pdh_pdl_2026-12-22"))
import engine_history as eh
SID = "A7_LATE_LEVEL_BOUNCE"


def run_day(x):
    from app.modules.strategies.replay import run_replay
    try:
        snaps, ticks = eh.snapshots(x)
    except Exception as exc:
        return x, f"skip {exc!r}"
    if not snaps:
        return x, "skip no nifty"
    res = asyncio.run(run_replay(snaps, [], [], strategies=[SID], nifty_ticks=ticks))
    return x, [dict(day=x, sig=t.signal_type, typ=t.option_type.value, strike=t.strike, entry=t.entry_time[11:19],
                    exit=(t.exit_time or "")[11:19], p_in=t.entry_price, p_out=t.exit_price, net=t.net_pnl, reason=t.exit_reason)
               for t in res.closed + res.open_trades]


if __name__ == "__main__":
    os.environ["R_UNLOCK_2026"] = "1"
    from bench import ALL
    days = [x for x in ALL if x[:4] in ("2025", "2026")]
    E, skipped = [], {}
    with ProcessPoolExecutor(8, initializer=eh._init) as ex:
        for x, r in ex.map(run_day, days, chunksize=4):
            if isinstance(r, str):
                skipped[x] = r
            else:
                E += r
    pickle.dump(E, open(os.path.join(HERE, "engine_a7_trades.pkl"), "wb"))
    import entries_exits as ee
    from levels import stats
    ee.D = ee.load()
    keep = []; orig = ee.stats; ee.stats = lambda tr, y: keep.append(tr) or {}
    ee.run(("yesterday high/low from 11:26", "always bounce", "close 10 pts past, 5 min", "hold 60")); ee.stats = orig
    R = keep[0]
    print(f"{len(days)} days, {len(skipped)} skipped; 10 lots, after charges")
    print(f"  {'':10} {'year':5} {'n':>4} {'won':>4} {'net':>9} {'w/o5':>9} {'mo+':>5} {'t':>5}")
    for name, tr in (("engine", [(t["day"], t["net"]) for t in E]), ("research", R)):
        for y in ("2025", "2026"):
            a = stats(tr, y)
            print(f"  {name:10} {y:5} {a['n']:4} {a['won']:4.0%} {a['net']:9.0f} {a['wo5']:9.0f} {a['mpos']:2}/{a['mn']:<2} {a['t']:5.2f}")
    ed, rd = defaultdict(float), defaultdict(float)
    for t in E: ed[t["day"]] += t["net"]
    for d, n in R: rd[d] += n
    both = set(ed) & set(rd)
    print(f"  days with a trade: engine {len(ed)}, research {len(rd)}, both {len(both)}; engine only {len(set(ed) - both)} "
          f"({sum(ed[d] for d in set(ed) - both):.0f}), research only {len(set(rd) - both)} ({sum(rd[d] for d in set(rd) - both):.0f}); "
          f"on shared days engine minus research {sum(ed[d] - rd[d] for d in both):.0f}")
    print("  reasons:", {r: sum(t["reason"] == r for t in E) for r in {t["reason"] for t in E}})
    print("  engine only:", sorted(set(ed) - both)[:12], " research only:", sorted(set(rd) - both)[:12])
