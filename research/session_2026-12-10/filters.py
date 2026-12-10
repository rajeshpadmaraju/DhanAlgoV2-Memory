"""Engine replay of S1_FADE_V2 with an extra ENTRY filter (10 lots, 30s snapshots, all 8 days)."""
import asyncio, sys, logging, statistics, itertools
from datetime import datetime
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
logging.basicConfig(level=logging.ERROR)
from app.config.settings import settings
from app.modules.strategies import config as cfg
from app.modules.strategies.models import OptionType
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine, load_market_data, load_recording
cfg.ENFORCE_STRATEGY_LIMITS = False; cfg.TRADE_LOTS_OVERRIDE = 10
DAYS = ["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10"]
MD = {}
def market(d):
    if d not in MD:
        snaps, rv = load_recording(Path(settings.snapshot_recording_dir) / f"snapshots-{d}.jsonl")
        candles, vix, _ = load_market_data(d, snaps, rv); MD[d] = (snaps, candles, vix)
    return MD[d]
V2 = "S1_FADE_V2"
class FEngine(ReplayEngine):
    flt = None
    async def _enter_trade(self, snap, strategy_id, signal_type, wall, option_type, *a, **k):
        if strategy_id == V2 and self.flt is not None and not self.flt(self, snap, option_type, wall):
            return
        return await super()._enter_trade(snap, strategy_id, signal_type, wall, option_type, *a, **k)
def spots(eng, snap, minutes):
    t = datetime.fromisoformat(snap.ts).timestamp()
    return [s.spot for s in eng.history if 0 <= t - datetime.fromisoformat(s.ts).timestamp() <= minutes * 60]
def mom(eng, snap, option_type, minutes):
    w = spots(eng, snap, minutes)
    if len(w) < minutes * 2 * 0.7: return None
    return (snap.spot - w[0]) * (1 if option_type == OptionType.CE else -1)
def rng(eng, snap, minutes):
    w = spots(eng, snap, minutes)
    if len(w) < minutes * 2 * 0.7: return None
    return max(w) - min(w)
async def run_day(d, flt):
    snaps, candles, vix = market(d)
    store = InMemoryStrategyStore(); eng = FEngine(store, candles, vix, [V2]); eng.flt = flt
    for s in snaps: await eng.process_snapshot(s, datetime.fromisoformat(s.ts))
    return sorted(store.closed, key=lambda t: t.entry_time)
CACHE = {}
def run(name, flt):
    if name not in CACHE:
        CACHE[name] = {d: asyncio.run(run_day(d, flt)) for d in DAYS}
    return CACHE[name]
def summ(name, flt, base=None):
    r = run(name, flt); per = {d: sum(t.net_pnl for t in r[d]) for d in DAYS}; n = sum(len(r[d]) for d in DAYS)
    wins = sum(1 for d in DAYS for t in r[d] if t.net_pnl > 0); tot = sum(per.values())
    worst = min(per.values())
    s = f"{name:34s} {tot:+9,.0f} | trades {n:2d} win {wins/max(n,1):4.0%} | days +/-: {sum(v>0 for v in per.values())}/{sum(v<0 for v in per.values())} | worst day {worst:+8,.0f} | " + " ".join(f"{d[8:]}:{per[d]:+7,.0f}" for d in DAYS)
    return tot, per, s
if __name__ == "__main__":
    b_tot, b_per, s = summ("V2 as it is", None); print(s)
    print("\n== A. momentum confirmation: NIFTY must have moved >= X points in the trade's direction over the last N min")
    grid = {}
    for N in (5, 10, 15, 20, 30):
        for X in (5, 10, 15, 20, 25, 30):
            nm = f"mom{N}m >= {X}"
            grid[nm] = summ(nm, lambda e, s_, o, w, N=N, X=X: (m := mom(e, s_, o, N)) is not None and m >= X)
            print("  ", grid[nm][2])
    d = [v[0] - b_tot for v in grid.values()]
    print(f"   {sum(x>0 for x in d)}/{len(d)} settings beat V2; median change {statistics.median(d):+,.0f}")
    print("\n== B. not against the move: skip only when NIFTY moved >= X points AGAINST the trade in N min")
    for N in (15, 30):
        for X in (10, 20, 30):
            nm = f"against{N}m < {X}"; print("  ", summ(nm, lambda e, s_, o, w, N=N, X=X: (m := mom(e, s_, o, N)) is None or m > -X)[2])
    print("\n== C. market must be moving: 30-min (or 15-min) NIFTY range >= X points")
    for N in (15, 30, 45):
        for X in (20, 30, 45, 60):
            nm = f"range{N}m >= {X}"; print("  ", summ(nm, lambda e, s_, o, w, N=N, X=X: (r := rng(e, s_, N)) is not None and r >= X)[2])
    print("\n== D. time windows")
    for nm, f in (("no entries 12:00-13:00", lambda e, s_, o, w: not (12 <= int(s_.ts[11:13]) < 13)),
                  ("entries only before 12:00", lambda e, s_, o, w: int(s_.ts[11:13]) < 12),
                  ("entries only before 11:30", lambda e, s_, o, w: s_.ts[11:16] < "11:30")):
        print("  ", summ(nm, f)[2])
    import pickle
    pickle.dump({k: (v[0], v[1]) for k, v in grid.items()}, open(Path(__file__).parent / "momgrid.pkl", "wb"))
    # leave-one-day-out for the momentum grid
    print("\n== Leave-one-day-out, momentum grid")
    oos = 0
    for day in DAYS:
        best = max(grid, key=lambda k: sum(v for dd, v in grid[k][1].items() if dd != day))
        dlt = grid[best][1][day] - b_per[day]; oos += dlt
        print(f"   {day[8:]}: picks '{best}' -> {grid[best][1][day]:+,.0f} vs V2 {b_per[day]:+,.0f} ({dlt:+,.0f})")
    print(f"   out-of-sample total change vs V2: {oos:+,.0f} (V2 total {b_tot:+,.0f})")
