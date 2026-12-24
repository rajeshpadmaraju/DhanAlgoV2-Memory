"""B1-B9 AS BUILT (app/modules/strategies/b_bands.py) through the real engine on 2025 and 2026. Nothing is tuned.

Real Dhan data only:
  NIFTY     Dhan's 1-minute candles (data/server/nifty): today's 5-minute candles, and the days before for the bands
  options   Dhan's option history (ATM +-10 strikes, 1-minute OHLC + OI), to 15 Dec 2026
Each minute gives the engine two snapshots, never anything later than their own time:
  hh:mm:01  NIFTY and option prices = the minute's open,  OI = the minute before
  hh:mm:59  NIFTY and option prices = the minute's close, OI = this minute
Between them a held option whose LOW reached its 30% safety stop gets one tick at the stop (or at the open if lower),
as the live tick stop would see it. Ask = bid = LTP; the engine adds its 0.5% slippage on each side.
10 lots of 65 in every year, today's charges, day stop Rs 1,000 a lot, 15-minute pause, no entry on expiry afternoon.
"""
import asyncio, datetime as dt, logging, os, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "strategy_finder"))
import data as D  # noqa: E402  (also puts the backend on the path)
from app.modules.market_data.models import Candle  # noqa: E402
from app.modules.market_data.nifty_history import NiftyHistory  # noqa: E402
from app.modules.strategies import b_bands, config as cfg  # noqa: E402
from app.modules.strategies.indicators import Snapshot, StrikePoint  # noqa: E402
from app.modules.strategies.models import OptionType  # noqa: E402
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine  # noqa: E402

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
OUT = f"{HERE}/history_trades.pkl"
_N = {}


def setup():
    logging.disable(logging.CRITICAL)
    cfg.TRADE_LOTS_OVERRIDE, cfg.DAY_STOP_LOSS_PER_LOT, cfg.ENFORCE_STRATEGY_LIMITS = 10, 1000.0, False
    b_bands._history = _N["store"] = NiftyHistory(B + "/data/server/nifty")


def ffill(a):
    a = a.copy()
    for m in range(1, len(a)):
        if np.isnan(a[m, 3]):
            a[m] = a[m - 1, 3]
    return a


def nifty_day(x):
    rows = _N["store"].days(int(x[:4])).get(x)
    a = np.full((375, 4), np.nan)
    if rows:
        for r in rows[1]:
            m = r[0] % 86400 // 60 - 555
            if 0 <= m < 375:
                a[m] = r[1:5]
    return rows, a


def run_day(x):
    rows, a = nifty_day(x)
    if rows is None or (~np.isnan(a[:, 3])).sum() < 370 or np.isnan(a[0, 3]):
        return x, "no full NIFTY day"
    n = ffill(a)
    z = D.bench.Day(x)
    close = n[:, 3]
    K = [float(k) for k in z.K]
    px = {(k, sd): D.filled(z, close, k, sd) for k in K for sd in (0, 1)}
    low = {(k, sd): z.L[:, i, sd] for i, k in enumerate(K) for sd in (0, 1)}
    iv = np.nan_to_num(z.OI)
    base = dt.datetime.fromisoformat(x).replace(hour=9, minute=15, tzinfo=IST)
    candles = [Candle(security_id="13", timeframe="5m", bucket_time=b.start, open=b.open, high=b.high, low=b.low, close=b.close,
                      volume=0, is_closed=True) for b in b_bands.bars_from_minutes(rows[1])]
    store = InMemoryStrategyStore()
    e = ReplayEngine(store, candles, [], list(cfg.B_STRATEGY_IDS))
    val = lambda v: 0.0 if np.isnan(v) else float(v)                             # noqa: E731

    def snap(m, sec, which, oim):
        pts = {}
        for i, k in enumerate(K):
            c, p = val(px[(k, 0)][which][m]), val(px[(k, 1)][which][m])
            pts[k] = StrikePoint(strike=k, ce_oi=int(iv[max(oim, 0), i, 0]), pe_oi=int(iv[max(oim, 0), i, 1]), ce_ltp=c, ce_ask=c, ce_bid=c,
                                 pe_ltp=p, pe_ask=p, pe_bid=p, ce_sid=f"C{int(k)}", pe_sid=f"P{int(k)}")
        when = base + dt.timedelta(minutes=m, seconds=sec)
        spot = float(n[m, 0] if which == 0 else n[m, 3])
        ce, pe = sum(q.ce_oi for q in pts.values()), sum(q.pe_oi for q in pts.values())
        return Snapshot(ts=when.isoformat(), epoch=int(when.timestamp()) + 19800, spot=spot, atm=float(round(spot / 50) * 50),
                        pcr=pe / ce if ce else 1.0, expiry=z.exp, points=pts), when

    async def go():
        for m in range(375):
            s, when = snap(m, 1, 0, m - 1)
            await e.process_snapshot(s, when)
            mid = when + dt.timedelta(seconds=29)
            for t in sorted(e.open_trades, key=lambda t: -t.sl_premium):       # a falling price meets the highest stop first
                if t not in e.open_trades:
                    continue
                sd = 0 if t.option_type == OptionType.CE else 1
                lo = low[(t.strike, sd)][m]
                if not np.isnan(lo) and lo <= t.sl_premium:
                    await e.apply_tick_price(t.security_id, min(t.sl_premium, val(px[(t.strike, sd)][0][m])), mid)
            s, when = snap(m, 59, 2, m)
            await e.process_snapshot(s, when)
    asyncio.run(go())
    note = b_bands.state(e).previous_note
    return x, dict(note=note, left=len(e.open_trades), trades=[dict(
        s=t.strategy, day=x, sig=t.signal_type, typ=t.option_type.value, strike=t.strike, entry=t.entry_time[11:19], exit=t.exit_time[11:19],
        p_in=t.entry_price, p_out=t.exit_price, gross=t.gross_pnl, net=t.net_pnl, reason=t.exit_reason, spot=t.entry_spot, stop=t.sl_spot,
        qty=t.quantity, expiry=z.exp == x, notes=t.notes) for t in store.closed])


def days():
    return [x for x in D.bench.ALL if x[:4] in ("2025", "2026")]


if __name__ == "__main__":
    t0, todo = time.time(), days()
    if len(sys.argv) > 1:
        todo = [x for x in todo if x.startswith(sys.argv[1])]
    trades, skipped, bare = [], {}, []
    with ProcessPoolExecutor(12, initializer=setup) as ex:
        for x, r in ex.map(run_day, todo, chunksize=3):
            if isinstance(r, str):
                skipped[x] = r
                continue
            assert r["left"] == 0, x
            trades += r["trades"]
            if not r["note"].startswith("earlier days"):
                bare.append((x, r["note"]))
    if len(sys.argv) == 1:
        pickle.dump(dict(trades=trades, days=[x for x in todo if x not in skipped], skipped=skipped, bare=bare), open(OUT, "wb"))
    print(f"{len(todo) - len(skipped)} days, {len(trades)} trades in {time.time() - t0:.0f} s; skipped {skipped}; days without earlier candles: {bare}")
    for s in cfg.B_STRATEGY_IDS:
        v = [t["net"] for t in trades if t["s"] == s]
        print(f"  {s:22} {len(v):5} {sum(v):12,.0f}")
