"""S18_EXPIRY_PULLBACK AS BUILT (app/modules/strategies/s18_expiry_pullback.py) through the real engine, every expiry day and day before
it, Jan 2022 - Dec 2026. Same feed as research/b_strategies_2026-12-24/history.py: real Dhan candles and option history, two snapshots a
minute (its open and its close, OI never from the future), one tick at the 30% stop when the minute's low reached it.
10 lots of 65, today's charges, 0.5% slippage a side, day stop Rs 1,000 a lot. Writes engine.pkl (not kept in git)."""
import asyncio, datetime as dt, logging, os, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
os.environ["R_UNLOCK_2026"] = os.environ["FINDER_2026"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "strategy_finder"))
import data as D
from app.core import nse_session
from app.modules.market_data.models import Candle
from app.modules.market_data.nifty_history import NiftyHistory
from app.modules.strategies import b_bands, config as cfg
from app.modules.strategies.indicators import Snapshot, StrikePoint
from app.modules.strategies.models import OptionType
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine
IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); SID = "S18_EXPIRY_PULLBACK"; N = {}
CAL = set(D.bench.CAL)
def holidays():
    a, z = dt.date(2022, 1, 1), dt.date(2026, 12, 25); out = set()
    while a <= z:
        if a.weekday() < 5 and a.isoformat() not in CAL: out.add(a.isoformat())
        a += dt.timedelta(days=1)
    return frozenset(out)
def setup():
    logging.disable(logging.CRITICAL)
    cfg.TRADE_LOTS_OVERRIDE, cfg.DAY_STOP_LOSS_PER_LOT, cfg.ENFORCE_STRATEGY_LIMITS = 10, 1000.0, False
    h = holidays(); nse_session.nse_holidays = lambda: h                     # the live file starts in Dec 2026
    b_bands._history = N["store"] = NiftyHistory(B + "/data/server/nifty")
def run_day(x):
    rows = N["store"].days(int(x[:4])).get(x); a = np.full((375, 4), np.nan)
    for r in (rows[1] if rows else []):
        m = r[0] % 86400 // 60 - 555
        if 0 <= m < 375: a[m] = r[1:5]
    if (~np.isnan(a[:, 3])).sum() < 370 or np.isnan(a[0, 3]): return x, "no full NIFTY day"
    for m in range(1, 375):
        if np.isnan(a[m, 3]): a[m] = a[m - 1, 3]
    z = D.bench.Day(x); K = [float(k) for k in z.K]; oi = np.nan_to_num(z.OI)
    px = {(k, sd): D.filled(z, a[:, 3], k, sd) for k in K for sd in (0, 1)}; low = {(k, sd): z.L[:, i, sd] for i, k in enumerate(K) for sd in (0, 1)}
    base = dt.datetime.fromisoformat(x).replace(hour=9, minute=15, tzinfo=IST)
    candles = [Candle(security_id="13", timeframe="5m", bucket_time=b.start, open=b.open, high=b.high, low=b.low, close=b.close, volume=0, is_closed=True) for b in b_bands.bars_from_minutes(rows[1])]
    store = InMemoryStrategyStore(); e = ReplayEngine(store, candles, [], [SID]); val = lambda v: 0.0 if np.isnan(v) else float(v)
    def snap(m, sec, which, om):
        pts = {}
        for i, k in enumerate(K):
            c, p = val(px[(k, 0)][which][m]), val(px[(k, 1)][which][m])
            pts[k] = StrikePoint(strike=k, ce_oi=int(oi[max(om, 0), i, 0]), pe_oi=int(oi[max(om, 0), i, 1]), ce_ltp=c, ce_ask=c, ce_bid=c, pe_ltp=p, pe_ask=p, pe_bid=p, ce_sid=f"C{int(k)}", pe_sid=f"P{int(k)}")
        when = base + dt.timedelta(minutes=m, seconds=sec); spot = float(a[m, 0] if which == 0 else a[m, 3])
        return Snapshot(ts=when.isoformat(), epoch=int(when.timestamp()) + 19800, spot=spot, atm=float(round(spot / 50) * 50), pcr=1.0, expiry=z.exp, points=pts), when
    async def go():
        for m in range(375):
            s, when = snap(m, 1, 0, m - 1); await e.process_snapshot(s, when)
            for t in list(e.open_trades):
                sd = 0 if t.option_type == OptionType.CE else 1; lo = low[(t.strike, sd)][m]
                if not np.isnan(lo) and lo <= t.sl_premium: await e.apply_tick_price(t.security_id, min(t.sl_premium, val(px[(t.strike, sd)][0][m])), when + dt.timedelta(seconds=29))
            s, when = snap(m, 59, 2, m); await e.process_snapshot(s, when)
    asyncio.run(go())
    assert not e.open_trades, x
    return x, [dict(day=x, dte=z.dte, sig=t.signal_type, strike=t.strike, entry=t.entry_time[11:19], exit=t.exit_time[11:19], p_in=t.entry_price, p_out=t.exit_price, net=t.net_pnl, reason=t.exit_reason, qty=t.quantity, notes=t.notes) for t in store.closed]
if __name__ == "__main__":
    t0 = time.time(); todo = [x for x in D.bench.ALL if x <= "2026-12-22" and D.bench.Day(x).dte <= 1]; T, skip = [], {}
    if len(sys.argv) > 1: todo = todo[:int(sys.argv[1])]
    with ProcessPoolExecutor(8, initializer=setup) as ex:
        for x, r in ex.map(run_day, todo, chunksize=3):
            if isinstance(r, str): skip[x] = r
            else: T += r
    pickle.dump(([x for x in todo if x not in skip], T), open(HERE + "/engine.pkl", "wb"))
    print(f"{len(todo) - len(skip)} days, {len(T)} trades, net {sum(t['net'] for t in T):,.0f}, {time.time() - t0:.0f} s; skipped {skip}")
