"""Engine replay with the recorded ticks fed between the 30s snapshots (as the live engine sees them)."""
import asyncio, gzip, sys, logging, bisect, heapq
from datetime import datetime, timezone, timedelta
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
logging.basicConfig(level=logging.ERROR)
from app.config.settings import settings
from app.modules.strategies import config as cfg
from app.modules.strategies import s1_fade_v3 as s1v3
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine, load_market_data, load_recording
IST = timezone(timedelta(hours=5, minutes=30))
cfg.ENFORCE_STRATEGY_LIMITS = False; cfg.TRADE_LOTS_OVERRIDE = 10
REC = Path(settings.snapshot_recording_dir)
_ticks = {}
def load_ticks(day):
    if day not in _ticks:
        out = {}
        with gzip.open(REC / f"ticks-{day}.csv.gz", "rt") as fh:
            for line in fh:
                p = line.split(",")
                try: out.setdefault(p[1], ([], []))
                except IndexError: continue
                try:
                    ts = int(p[0]) / 1000.0; px = float(p[2])
                except ValueError: continue
                out[p[1]][0].append(ts); out[p[1]][1].append(px)
        _ticks[day] = out
    return _ticks[day]
_md = {}
def market(day):
    if day not in _md:
        snaps, rv = load_recording(REC / f"snapshots-{day}.jsonl")
        candles, vix, _ = load_market_data(day, snaps, rv)
        _md[day] = (snaps, candles, vix)
    return _md[day]

async def run(day, strategies, use_ticks=True):
    snaps, candles, vix = market(day)
    ticks = load_ticks(day) if use_ticks else {}
    store = InMemoryStrategyStore(); eng = ReplayEngine(store, candles, vix, strategies)
    prev = None
    for snap in snaps:
        cur = datetime.fromisoformat(snap.ts).timestamp()
        if use_ticks and prev is not None and eng.open_trades:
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

def pause_from_sale(on):
    """V3 variant: the re-entry pause counts from the actual (later) sale, so entries can drift."""
    if on and not hasattr(s1v3, "_orig"):
        s1v3._orig = s1v3.start_bounce_wait
        def patched(trade, *a, **k):
            r = s1v3._orig(trade, *a, **k); trade.exit_signal_time = None; return r
        s1v3.start_bounce_wait = patched
    elif not on and hasattr(s1v3, "_orig"):
        s1v3.start_bounce_wait = s1v3._orig; del s1v3._orig

def fmt(t):
    return f'{t.entry_time[11:19]} {t.strike:.0f}{t.option_type.value} {t.entry_price:7.2f} -> {t.exit_time[11:19]} {t.exit_price:7.2f} {t.exit_reason:22s} net {t.net_pnl:+8,.0f}'

if __name__ == "__main__":
    days = sys.argv[1:] or ["2026-12-09"]
    tot = {"V2": 0, "V3 pause from signal": 0, "V3 pause from sale (drift)": 0}
    for day in days:
        pause_from_sale(False)
        both = asyncio.run(run(day, ["S1_FADE_V2", "S1_FADE_V3"]))
        v2 = [t for t in both if t.strategy == "S1_FADE_V2"]; v3 = [t for t in both if t.strategy == "S1_FADE_V3"]
        pause_from_sale(True)
        v3d = [t for t in asyncio.run(run(day, ["S1_FADE_V3"])) if t.strategy == "S1_FADE_V3"]
        pause_from_sale(False)
        n2, n3, n3d = (sum(t.net_pnl for t in x) for x in (v2, v3, v3d))
        tot["V2"] += n2; tot["V3 pause from signal"] += n3; tot["V3 pause from sale (drift)"] += n3d
        print(f"\n=== {day} (tick-level engine replay, 10 lots): V2 {n2:+,.0f} ({len(v2)}) | V3 {n3:+,.0f} ({len(v3)}), diff {n3-n2:+,.0f} | V3 with drift {n3d:+,.0f} ({len(v3d)}), diff {n3d-n2:+,.0f}")
        if len(days) == 1:
            for name, x in (("V2", v2), ("V3 (pause from signal)", v3), ("V3 (pause from the sale: entries drift)", v3d)):
                print(" ", name); [print("    ", fmt(t)) for t in x]
    if len(days) > 1:
        print("\nTOTAL", {k: round(v) for k, v in tot.items()}, "| V3-V2", round(tot["V3 pause from signal"] - tot["V2"]), "| drift-V2", round(tot["V3 pause from sale (drift)"] - tot["V2"]))
