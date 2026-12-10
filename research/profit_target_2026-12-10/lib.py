"""
Engine replay with the recorded ticks fed between the 30s snapshots (as the live engine sees them).
Days with a tick file (3, 4, 7, 8, 9, 10 Dec) replay tick by tick; 1 and 2 Dec have only the 30s snapshots.
Run from the backend folder: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this folder>/<script>.py
"""
import asyncio, bisect, gzip, logging, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
logging.basicConfig(level=logging.ERROR)
from app.config.settings import settings
from app.modules.strategies import config as cfg
from app.modules.strategies import engine as engine_mod
from app.modules.strategies import s1_fade_v4 as s1v4
from app.modules.strategies import s1_fade_v5 as s1v5
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine, load_market_data, load_recording

IST = timezone(timedelta(hours=5, minutes=30))
cfg.ENFORCE_STRATEGY_LIMITS = False
cfg.TRADE_LOTS_OVERRIDE = 10
REC = Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data/recordings")
DAYS = ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10"]
TICK_DAYS = [d for d in DAYS if (REC / f"ticks-{d}.csv.gz").exists() and (REC / f"ticks-{d}.csv.gz").stat().st_size > 10_000]
V2, V4, V5 = "S1_FADE_V2", "S1_FADE_V4", "S1_FADE_V5"

_ticks, _md = {}, {}


def load_ticks(day):
    if day not in _ticks:
        out = {}
        if day in TICK_DAYS:
            with gzip.open(REC / f"ticks-{day}.csv.gz", "rt") as fh:
                for line in fh:
                    p = line.split(",")
                    try:
                        ts = int(p[0]) / 1000.0; px = float(p[2])
                    except (ValueError, IndexError):
                        continue
                    a = out.setdefault(p[1], ([], []))
                    a[0].append(ts); a[1].append(px)
        _ticks[day] = out
    return _ticks[day]


def market(day):
    if day not in _md:
        snaps, rv = load_recording(REC / f"snapshots-{day}.jsonl")
        candles, vix, _ = load_market_data(day, snaps, rv)
        _md[day] = (snaps, candles, vix)
    return _md[day]


async def _run(day, strategies):
    snaps, candles, vix = market(day)
    ticks = load_ticks(day)
    store = InMemoryStrategyStore(); eng = ReplayEngine(store, candles, vix, strategies)
    prev = None
    for snap in snaps:
        cur = datetime.fromisoformat(snap.ts).timestamp()
        if ticks and prev is not None and eng.open_trades:
            feed = []
            for sid in {t.security_id for t in eng.open_trades if t.security_id and t.strategy != cfg.S6_STRATEGY_ID}:
                ts, px = ticks.get(sid, ([], []))
                a, b = bisect.bisect_right(ts, prev), bisect.bisect_right(ts, cur)
                feed += [(ts[i], sid, px[i]) for i in range(a, b)]
            for t_, sid, px in sorted(feed):
                if any(t.security_id == sid for t in eng.open_trades):
                    await eng.apply_tick_price(sid, px, datetime.fromtimestamp(t_, tz=IST))
        await eng.process_snapshot(snap, datetime.fromisoformat(snap.ts))
        prev = cur
    return sorted(store.closed, key=lambda t: t.entry_time)


def run(day, strategies, *, target=None, through=None, day_stop=None, v4_entries=False):
    """
    Replay one day. target/through/day_stop override the settings for this run only.
    day_stop sets the COMMON amount per lot; the expiry scalp keeps its own
    cfg.S7_DAY_STOP_LOSS_PER_LOT (2,000 since 11 Dec) unless day_stop=0, which
    switches every day stop off.
    """
    keep = (cfg.S1V5_PROFIT_TARGET_PCT, cfg.S1V5_TARGET_THROUGH, cfg.DAY_STOP_LOSS_PER_LOT, engine_mod.StrategyEngine._enter_trade)
    if target is not None: cfg.S1V5_PROFIT_TARGET_PCT = target
    if through is not None: cfg.S1V5_TARGET_THROUGH = through
    if day_stop is not None: cfg.DAY_STOP_LOSS_PER_LOT = day_stop
    if v4_entries:   # version 5 takes only the entries version 4's two rules allow
        orig = keep[3]
        async def gated(self, snap, strategy_id, signal_type, wall, option_type, *a, **k):
            if strategy_id == V5 and s1v4.entry_block(self, snap, option_type) is not None:
                return
            return await orig(self, snap, strategy_id, signal_type, wall, option_type, *a, **k)
        engine_mod.StrategyEngine._enter_trade = gated
    try:
        return asyncio.run(_run(day, strategies))
    finally:
        cfg.S1V5_PROFIT_TARGET_PCT, cfg.S1V5_TARGET_THROUGH, cfg.DAY_STOP_LOSS_PER_LOT, engine_mod.StrategyEngine._enter_trade = keep


def all_days(strategy, **kw):
    """{day: [trades]} for one strategy over every recorded day."""
    return {d: [t for t in run(d, [strategy], **kw) if t.strategy == strategy] for d in DAYS}


def net(trades): return sum(t.net_pnl for t in trades)
def total(per_day): return sum(net(v) for v in per_day.values())
def count(per_day): return sum(len(v) for v in per_day.values())


def fmt(t):
    return (f"{t.entry_time[11:19]} {t.strike:.0f}{t.option_type.value} {t.entry_price:7.2f} -> {t.exit_time[11:19]} "
            f"{t.exit_price:7.2f} {t.exit_reason:20s} net {t.net_pnl:+8,.0f}")
