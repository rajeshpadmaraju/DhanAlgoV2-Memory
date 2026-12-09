"""Replay each recorded day (S1_FADE_V2 only, 10 lots, limits off) and dump the trades."""
import asyncio, json, sys, logging
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
logging.basicConfig(level=logging.ERROR)
from app.config.settings import settings
from app.modules.strategies import config as cfg
from app.modules.strategies.replay import load_market_data, load_recording, run_replay
cfg.ENFORCE_STRATEGY_LIMITS = False
cfg.TRADE_LOTS_OVERRIDE = 10
OUT = Path(__file__).parent / "trades.json"
days = ["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09"]
out = []
for d in days:
    path = Path(settings.snapshot_recording_dir) / f"snapshots-{d}.jsonl"
    snaps, rv = load_recording(path)
    candles, vix, notes = load_market_data(d, snaps, rv)
    res = asyncio.run(run_replay(snaps, candles, vix, ["S1_FADE_V2"]))
    for t in sorted(res.closed, key=lambda t: t.entry_time):
        out.append(dict(day=d, id=t.id, sid=t.security_id, strike=t.strike, opt=t.option_type.value, signal=t.signal_type,
                        entry_time=t.entry_time, entry=t.entry_price, exit_time=t.exit_time, exit=t.exit_price,
                        reason=t.exit_reason, qty=t.quantity, gross=t.gross_pnl, net=t.net_pnl, charges=t.charges,
                        wall=t.wall_strike, entry_spot=t.entry_spot, sl=t.sl_premium, t1=t.target1, t2=t.target2,
                        sl_spot=t.sl_spot, notes=t.notes))
    print(d, len(res.closed), round(sum(t.net_pnl for t in res.closed)), notes)
OUT.write_text(json.dumps(out, indent=1))
