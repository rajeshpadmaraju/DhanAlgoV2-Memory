import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2"); logging.basicConfig(level=logging.ERROR)
from app.config.settings import settings
from app.modules.strategies import config as cfg
from app.modules.strategies.replay import load_market_data, load_recording, run_replay
cfg.ENFORCE_STRATEGY_LIMITS = False; cfg.TRADE_LOTS_OVERRIDE = 10
T = {"S1_FADE_V2": 0, "S1_FADE_V4": 0}; N = {"S1_FADE_V2": 0, "S1_FADE_V4": 0}
for d in ["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10"]:
    snaps, rv = load_recording(Path(settings.snapshot_recording_dir) / f"snapshots-{d}.jsonl")
    candles, vix, _ = load_market_data(d, snaps, rv)
    res = asyncio.run(run_replay(snaps, candles, vix, ["S1_FADE_V2", "S1_FADE_V4"]))
    out = []
    for k in T:
        x = [t for t in res.closed if t.strategy == k]; n = sum(t.net_pnl for t in x); T[k] += n; N[k] += len(x); out.append(f"{k[-2:]} {len(x)} trades {n:+9,.0f}")
    print(d, " | ".join(out))
    if d == "2026-12-10":
        for t in sorted(res.closed, key=lambda t: (t.strategy, t.entry_time)):
            print(f"     {t.strategy[-2:]} {t.entry_time[11:19]} {t.strike:.0f}{t.option_type.value} {t.entry_price:.2f} -> {t.exit_time[11:19]} {t.exit_price:.2f} {t.exit_reason} net {t.net_pnl:+,.0f}")
print("TOTAL", {k: (N[k], round(v)) for k, v in T.items()})
