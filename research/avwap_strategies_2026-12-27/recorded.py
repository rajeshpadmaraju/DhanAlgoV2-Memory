"""AV1-AV5 through the real engine on our recorded December days, the way the live engine will see them (10 lots).

Snapshots: the recorded 30 s option chains (prices, bid / ask, the day's volume per strike). Today's 1-minute NIFTY candles:
built from the recorded ticks, as the live feed builds them. Earlier days of the expiry week: prices from the NIFTY history,
option volume from those days' recordings. Nothing is fetched from Dhan.
"""
import asyncio, glob, logging, os, pickle, sys
from concurrent.futures import ProcessPoolExecutor

B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path.insert(0, B)
os.environ.setdefault("TRADE_LOTS_OVERRIDE", "10")
os.environ.setdefault("DAY_STOP_LOSS_PER_LOT", "1000")
HERE = os.path.dirname(os.path.abspath(__file__))
REC = f"{B}/data/server/recordings"


def run_day(path):
    day = os.path.basename(path)[10:20]
    logging.disable(logging.WARNING)
    from pathlib import Path
    from app.modules.market_data.models import Candle
    from app.modules.market_data.nifty_history import NiftyHistory
    from app.modules.strategies import avwap, b_bands, config as cfg
    from app.modules.strategies.replay import load_nifty_ticks, load_recording, run_replay
    store = NiftyHistory(B + "/data/server/nifty")
    b_bands._history = store
    avwap._volumes = avwap.RecordedVolume(REC)
    rows = store.days(int(day[:4])).get(day)
    if rows is None or len(rows[1]) < 370:
        return day, f"skipped: {0 if rows is None else len(rows[1])} of 375 NIFTY minutes in the history"
    candles = [Candle(security_id="13", timeframe="5m", bucket_time=b.start, open=b.open, high=b.high, low=b.low, close=b.close,
                      volume=0, is_closed=True) for b in b_bands.bars_from_minutes(rows[1])]
    snaps, vix = load_recording(Path(path))
    if len(snaps) < 600:
        return day, f"skipped: only {len(snaps)} snapshots recorded"
    tick_file = Path(f"{REC}/ticks-{day}.csv.gz")
    ticks = load_nifty_ticks(tick_file) if tick_file.is_file() else None
    box = {}
    real = avwap.observe

    async def observe(engine, snap):
        box["st"] = st = await real(engine, snap)
        return st
    avwap.observe = observe
    res = asyncio.run(run_replay(snaps, candles, vix, strategies=list(cfg.AV_STRATEGY_IDS), recording_dir=REC, nifty_ticks=ticks))
    st = box["st"]
    return day, dict(week=st.week_note, ticks=ticks is not None, minutes=len(st.rows), volume_minutes=len(st.meter.minutes), trades=[
        dict(s=t.strategy, day=day, sig=t.signal_type, typ=t.option_type.value, strike=t.strike, entry=t.entry_time[11:19],
             exit=(t.exit_time or "")[11:19], p_in=t.entry_price, p_out=t.exit_price, net=t.net_pnl, reason=t.exit_reason,
             spot=t.entry_spot, notes=t.notes) for t in res.closed + res.open_trades])


if __name__ == "__main__":
    trades, skipped = [], {}
    with ProcessPoolExecutor(8) as ex:
        for day, r in ex.map(run_day, sorted(glob.glob(f"{REC}/snapshots-*.jsonl"))):
            if isinstance(r, str):
                skipped[day] = r
                continue
            trades += r["trades"]
            print(f"{day}: {r['minutes']} price minutes{'' if r['ticks'] else ' (no ticks: from snapshots)'}, {r['volume_minutes']} volume minutes; {r['week']}; "
                  + (", ".join(f"{t['s'][:3]} {t['entry'][:5]} {t['typ'] if 'STRADDLE' not in t['sig'] else 'SELL'} {t['net']:+,.0f}" for t in r["trades"]) or "no trade"))
    pickle.dump(trades, open(os.path.join(HERE, "recorded_trades.pkl"), "wb"))
    for d, why in skipped.items():
        print(f"  {d} {why}")
    print(f"\n{'strategy':22} {'trades':>6} {'won':>5} {'net':>10}")
    for s in sorted({t["s"] for t in trades}):
        nets = [t["net"] for t in trades if t["s"] == s]
        print(f"{s:22} {len(nets):6} {sum(n > 0 for n in nets) / len(nets):5.0%} {sum(nets):10,.0f}")
    print(f"{'all':22} {len(trades):6} {sum(t['net'] > 0 for t in trades) / max(len(trades), 1):5.0%} {sum(t['net'] for t in trades):10,.0f}")
