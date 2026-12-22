"""The BUILT strategies (app/modules/strategies/a_levels.py) run through the real engine on the
2025-2026 1-minute history, to check them against the research backtest (a4_versions.py).

All inputs are real Dhan data:
  NIFTY   Dhan's own 1-minute candles (data/server/nifty/nifty-1m-YEAR.csv.gz)
  options Dhan's option history (ATM +-10 strikes, 1-minute OHLC + OI)
Each minute becomes two snapshots and two ticks, so the engine sees what the backtest sees:
  hh:mm:01  spot = the minute's open,  option prices = the minute's open,  OI = the minute before
  hh:mm:30  NIFTY ticks at the minute's high and low (the touch between snapshots, as live)
  hh:mm:59  spot = the minute's close, option prices = the minute's close, OI = this minute
Ask = bid = LTP (the engine adds its 0.5% slippage). 10 lots (TRADE_LOTS_OVERRIDE), Dhan charges,
the engine's own day stop, expiry-afternoon rule, one trade per level, 15:15 exit.
"""
import asyncio, logging, os, sys, pickle, datetime as dt
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path.insert(0, B)
sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/r_strategies_2026-12-16")
OUT = os.path.join(HERE, "engine_history_trades.pkl")
os.environ.setdefault("TRADE_LOTS_OVERRIDE", "10")    # the server's paper size (its .env); the research folder has none
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

_C = None


def _init():
    global _C
    logging.disable(logging.WARNING)
    from history import nifty
    from app.modules.market_data.nifty_history import NiftyHistory
    from app.modules.strategies import a_levels
    a_levels._history = NiftyHistory(B + "/data/server/nifty")
    _C = nifty()


def snapshots(x):
    from bench import day, EXP
    from history import ffill
    from app.modules.strategies.indicators import Snapshot, StrikePoint
    z = day(x)
    c = ffill(_C[x])
    if np.isnan(c[0, 3]):
        return [], []
    base = dt.datetime.fromisoformat(x).replace(hour=9, minute=15, tzinfo=IST)
    K = list(z.K)
    last = {}                                   # (strike, side) -> last known price

    def price(arr, m, i, side):
        v = arr[m, i, side]
        if np.isnan(v):
            return last.get((i, side), 0.0)
        last[(i, side)] = float(v)
        return float(v)

    def oi(m, i, side):
        v = z.OI[max(m, 0), i, side]
        return 0 if np.isnan(v) else int(v)

    snaps, ticks = [], []
    for m in range(375):
        for sec, spot, arr, oim in ((1, c[m, 0], z.O, m - 1), (59, c[m, 3], z.C, m)):
            when = base + dt.timedelta(minutes=m, seconds=sec)
            pts = {}
            for i, k in enumerate(K):
                ce, pe = price(arr, m, i, 0), price(arr, m, i, 1)
                pts[float(k)] = StrikePoint(strike=float(k), ce_oi=oi(oim, i, 0), pe_oi=oi(oim, i, 1),
                                            ce_ltp=ce, ce_ask=ce, ce_bid=ce, pe_ltp=pe, pe_ask=pe, pe_bid=pe,
                                            ce_sid=f"C{int(k)}", pe_sid=f"P{int(k)}")
            ce_t = sum(p.ce_oi for p in pts.values()); pe_t = sum(p.pe_oi for p in pts.values())
            snaps.append(Snapshot(ts=when.isoformat(), epoch=int(when.timestamp()) + 19800, spot=float(spot),
                                  atm=round(float(spot) / 50) * 50, pcr=pe_t / ce_t if ce_t else 1.0,
                                  expiry=EXP[x], points=pts))
            if sec == 1:
                t30 = (base + dt.timedelta(minutes=m, seconds=30)).timestamp()
                ticks += [(t30, float(c[m, 1])), (t30, float(c[m, 2]))]
    return snaps, ticks


def run_day(x):
    from app.modules.strategies import config as cfg
    from app.modules.strategies.replay import run_replay
    try:
        snaps, ticks = snapshots(x)
    except Exception as exc:
        return x, f"skip {exc!r}"
    if not snaps:
        return x, "skip no nifty"
    res = asyncio.run(run_replay(snaps, [], [], strategies=list(cfg.A_STRATEGY_IDS), nifty_ticks=ticks))
    return x, [dict(s=t.strategy, day=x, sig=t.signal_type, typ=t.option_type.value, strike=t.strike,
                    entry=t.entry_time[11:19], exit=(t.exit_time or "")[11:19], p_in=t.entry_price,
                    p_out=t.exit_price, net=t.net_pnl, reason=t.exit_reason, lots=t.lots)
               for t in res.closed + res.open_trades]


def main():
    os.environ["R_UNLOCK_2026"] = "1"
    from bench import ALL
    days = [x for x in ALL if x[:4] in ("2025", "2026")]
    trades, skipped = [], {}
    with ProcessPoolExecutor(8, initializer=_init) as ex:
        for x, r in ex.map(run_day, days, chunksize=4):
            if isinstance(r, str):
                skipped[x] = r
            else:
                trades += r
    pickle.dump(trades, open(OUT, "wb"))
    print(f"{len(days)} days, {len(skipped)} skipped, {len(trades)} trades")


if __name__ == "__main__":
    main()
