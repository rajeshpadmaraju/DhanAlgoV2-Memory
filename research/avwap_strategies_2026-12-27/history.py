"""AV1-AV5 AS BUILT (app/modules/strategies/avwap.py) through the real engine on 2025 and 2026. Nothing is tuned.

Real Dhan data only:
  NIFTY     Dhan's 1-minute candles (data/server/nifty): today's minutes, the earlier days of the expiry week, the 5-minute candles
  options   Dhan's option history (ATM +-10 strikes, 1-minute OHLC + OI + IV + volume)
Each minute gives the engine two snapshots, never anything later than their own time:
  hh:mm:01  NIFTY and option prices = the minute's open,  OI, IV and the day's volume so far = the minute before
  hh:mm:59  NIFTY and option prices = the minute's close, OI, IV and volume = this minute
The bought options (AV1, AV2, AV4, AV5): ask = bid = LTP, the engine adds its 0.5% slippage on each side.
The sold straddle (AV3) fills at the bid / ask as E1: its run has bid and ask 0.5% (at least 5 paise) away from the LTP.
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
from app.modules.strategies import avwap, b_bands, config as cfg  # noqa: E402
from app.modules.strategies.indicators import Snapshot, StrikePoint  # noqa: E402
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine  # noqa: E402

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
OUT = f"{HERE}/history_trades.pkl"
TRADING = set(D.bench.CAL)
_N = {}


class HistoryVolume:
    """Earlier days' option volume from the option history (what the recordings give the live engine)."""

    def meter(self, day, before_ts=""):
        return avwap.VolumeMeter(), None

    def day(self, day):
        if day not in D.bench.EXP or not os.path.exists(f"{D.bench.NPZ}/{day}.npz"):
            return None, None
        return [float(v) for v in D.bench.Day(day).vol], D.bench.EXP[day]


def setup():
    logging.disable(logging.CRITICAL)
    cfg.TRADE_LOTS_OVERRIDE, cfg.DAY_STOP_LOSS_PER_LOT, cfg.ENFORCE_STRATEGY_LIMITS = 10, 1000.0, False
    b_bands._history = _N["store"] = NiftyHistory(B + "/data/server/nifty")
    avwap._volumes = HistoryVolume()
    avwap.is_trading_day = lambda t: t.date().isoformat() in TRADING


def nifty_day(x):
    rows = _N["store"].days(int(x[:4])).get(x)
    a = np.full((375, 4), np.nan)
    if rows:
        for r in rows[1]:
            m = r[0] % 86400 // 60 - 555
            if 0 <= m < 375:
                a[m] = r[1:5]
    return rows, a


def ffill(a):
    a = a.copy()
    for m in range(1, len(a)):
        if np.isnan(a[m, 3]):
            a[m] = a[m - 1, 3]
    return a


def run_day(job):
    x, ids, spread = job
    rows, a = nifty_day(x)
    if rows is None or (~np.isnan(a[:, 3])).sum() < 370 or np.isnan(a[0, 3]):
        return x, "no full NIFTY day"
    n = ffill(a)
    z = D.bench.Day(x)
    close = n[:, 3]
    K = [float(k) for k in z.K]
    px = {(k, sd): D.filled(z, close, k, sd) for k in K for sd in (0, 1)}
    oi, iv = np.nan_to_num(z.OI), np.nan_to_num(z.IV)
    cum = np.cumsum(np.nan_to_num(z.V), axis=0)                                 # the day's volume so far, as the live chain shows it
    base = dt.datetime.fromisoformat(x).replace(hour=9, minute=15, tzinfo=IST)
    mk = lambda tf, start, o, h, lo, c: Candle(security_id="13", timeframe=tf, bucket_time=start, open=o, high=h, low=lo, close=c, volume=0, is_closed=True)  # noqa: E731
    five = [mk("5m", b.start, b.open, b.high, b.low, b.close) for b in b_bands.bars_from_minutes(rows[1])]
    one = [mk("1m", r[0], r[1], r[2], r[3], r[4]) for r in rows[1]]
    store = InMemoryStrategyStore()
    e = ReplayEngine(store, five, [], list(ids), one)
    val = lambda v: 0.0 if np.isnan(v) else float(v)                             # noqa: E731
    away = (lambda p: max(.05, p * .005)) if spread else (lambda p: 0.0)

    def snap(m, sec, which, seen):
        pts, q = {}, max(seen, 0)
        for i, k in enumerate(K):
            c, p = val(px[(k, 0)][which][m]), val(px[(k, 1)][which][m])
            pts[k] = StrikePoint(strike=k, ce_oi=int(oi[q, i, 0]), pe_oi=int(oi[q, i, 1]), ce_ltp=c, pe_ltp=p,
                                 ce_ask=round(c + away(c), 2), ce_bid=round(max(.05, c - away(c)), 2) if c else 0.0,
                                 pe_ask=round(p + away(p), 2), pe_bid=round(max(.05, p - away(p)), 2) if p else 0.0,
                                 ce_iv=float(iv[q, i, 0]), pe_iv=float(iv[q, i, 1]),
                                 ce_vol=int(cum[seen, i, 0]) if seen >= 0 else 0, pe_vol=int(cum[seen, i, 1]) if seen >= 0 else 0,
                                 ce_sid=f"C{int(k)}", pe_sid=f"P{int(k)}")
        when = base + dt.timedelta(minutes=m, seconds=sec)
        spot = float(n[m, 0] if which == 0 else n[m, 3])
        ce, pe = sum(q.ce_oi for q in pts.values()), sum(q.pe_oi for q in pts.values())
        return Snapshot(ts=when.isoformat(), epoch=int(when.timestamp()) + 19800, spot=spot, atm=float(round(spot / 50) * 50),
                        pcr=pe / ce if ce else 1.0, expiry=z.exp, points=pts), when

    async def go():
        for m in range(375):
            s, when = snap(m, 1, 0, m - 1)
            await e.process_snapshot(s, when)
            s, when = snap(m, 59, 2, m)
            await e.process_snapshot(s, when)
    asyncio.run(go())
    st = avwap.state(e)
    return x, dict(week=st.week_note, week_ok=st.week_ok, trend=st.trend_note, left=len(e.open_trades), said=dict(st.said), trades=[dict(
        s=t.strategy, day=x, sig=t.signal_type, typ=t.option_type.value, strike=t.strike, entry=t.entry_time[11:19], exit=t.exit_time[11:19],
        p_in=t.entry_price, p_out=t.exit_price, gross=t.gross_pnl, net=t.net_pnl, reason=t.exit_reason, spot=t.entry_spot,
        qty=t.quantity, expiry=z.exp == x, notes=t.notes) for t in store.closed])


def days():
    return [x for x in D.bench.ALL if x[:4] in ("2025", "2026")]


if __name__ == "__main__":
    t0, todo = time.time(), days()
    if len(sys.argv) > 1:
        todo = [x for x in todo if x.startswith(sys.argv[1])]
    jobs = [(x, cfg.AV_BUY_IDS, False) for x in todo] + [(x, cfg.AV_SELL_IDS, True) for x in todo]
    trades, skipped, no_week = [], {}, {}
    with ProcessPoolExecutor(12, initializer=setup) as ex:
        for x, r in ex.map(run_day, jobs, chunksize=3):
            if isinstance(r, str):
                skipped[x] = r
                continue
            assert r["left"] == 0, x
            trades += r["trades"]
            if not r["week_ok"]:
                no_week[x] = r["week"]
    if len(sys.argv) == 1:
        pickle.dump(dict(trades=trades, days=[x for x in todo if x not in skipped], skipped=skipped, no_week=no_week), open(OUT, "wb"))
    print(f"{len(todo) - len(skipped)} days, {len(trades)} trades in {time.time() - t0:.0f} s; skipped {skipped}; days without a week line: {no_week}")
    for s in cfg.AV_STRATEGY_IDS:
        v = [t["net"] for t in trades if t["s"] == s]
        print(f"  {s:22} {len(v):5} {sum(v):12,.0f}")
