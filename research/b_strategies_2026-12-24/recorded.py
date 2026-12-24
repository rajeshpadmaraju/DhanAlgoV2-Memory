"""B1-B9 through the real engine on our recorded December days (10 lots, day stop Rs 1,000 a lot).

Snapshots: the recorded 30 s option chains. 5-minute NIFTY candles of the day and of the days before: the NIFTY
history (Dhan's candles / recorded ticks), the same store the live engine reads. Nothing is fetched from Dhan.
"""
import asyncio, glob, logging, os, pickle, sys
from concurrent.futures import ProcessPoolExecutor

B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path.insert(0, B)
os.environ.setdefault("TRADE_LOTS_OVERRIDE", "10")
os.environ.setdefault("DAY_STOP_LOSS_PER_LOT", "1000")
HERE = os.path.dirname(os.path.abspath(__file__))
REC = [f"{B}/data/recordings", f"{B}/data/server/recordings"]


def files():
    out = {}
    for d in REC:
        for p in glob.glob(f"{d}/snapshots-*.jsonl"):
            day = os.path.basename(p)[10:20]
            if day not in out or os.path.getsize(p) > os.path.getsize(out[day]):
                out[day] = p
    return dict(sorted(out.items()))


def run_day(item):
    day, path = item
    logging.disable(logging.WARNING)
    from pathlib import Path
    from app.modules.market_data.models import Candle
    from app.modules.market_data.nifty_history import NiftyHistory
    from app.modules.strategies import b_bands, config as cfg
    from app.modules.strategies.replay import load_recording, run_replay
    store = NiftyHistory(B + "/data/server/nifty")
    b_bands._history = store
    rows = store.days(int(day[:4])).get(day)
    if rows is None or len(rows[1]) < 370:
        return day, f"skipped: {0 if rows is None else len(rows[1])} of 375 NIFTY minutes in the history"
    candles = [Candle(security_id="13", timeframe="5m", bucket_time=b.start, open=b.open, high=b.high, low=b.low, close=b.close,
                      volume=0, is_closed=True) for b in b_bands.bars_from_minutes(rows[1])]
    snaps, vix = load_recording(Path(path))
    if len(snaps) < 600:
        return day, f"skipped: only {len(snaps)} snapshots recorded"
    res = asyncio.run(run_replay(snaps, candles, vix, strategies=list(cfg.B_STRATEGY_IDS), recording_dir=os.path.dirname(path)))
    return day, [dict(s=t.strategy, day=day, sig=t.signal_type, typ=t.option_type.value, strike=t.strike, entry=t.entry_time[11:19],
                      exit=(t.exit_time or "")[11:19], p_in=t.entry_price, p_out=t.exit_price, net=t.net_pnl, reason=t.exit_reason,
                      spot=t.entry_spot, stop=t.sl_spot, notes=t.notes) for t in res.closed + res.open_trades]


if __name__ == "__main__":
    trades, skipped = [], {}
    with ProcessPoolExecutor(8) as ex:
        for day, r in ex.map(run_day, files().items()):
            if isinstance(r, str):
                skipped[day] = r
            else:
                trades += r
    pickle.dump(trades, open(os.path.join(HERE, "recorded_trades.pkl"), "wb"))
    days = sorted({t["day"] for t in trades})
    print(f"recorded days replayed: {len(days)} ({days[0]} to {days[-1]}); 10 lots, after charges")
    for d, why in skipped.items():
        print(f"  {d} {why}")
    print(f"\n{'strategy':22} {'trades':>6} {'won':>5} {'net':>10} {'best':>9} {'worst':>9}  exits")
    ids = sorted({t["s"] for t in trades})
    for s in ids:
        x = [t for t in trades if t["s"] == s]
        why = {}
        for t in x:
            why[t["reason"]] = why.get(t["reason"], 0) + 1
        nets = [t["net"] for t in x]
        print(f"{s:22} {len(x):6} {sum(n > 0 for n in nets) / len(x):5.0%} {sum(nets):10,.0f} {max(nets):9,.0f} {min(nets):9,.0f}  "
              + ", ".join(f"{k} {v}" for k, v in sorted(why.items(), key=lambda kv: -kv[1])))
    print(f"{'all':22} {len(trades):6} {sum(t['net'] > 0 for t in trades) / len(trades):5.0%} {sum(t['net'] for t in trades):10,.0f}")
