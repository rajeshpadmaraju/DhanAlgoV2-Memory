import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
logging.basicConfig(level=logging.ERROR)
from app.config.settings import settings
from app.modules.strategies import config as cfg
from app.modules.strategies.replay import load_market_data, load_recording, run_replay
cfg.ENFORCE_STRATEGY_LIMITS = False; cfg.TRADE_LOTS_OVERRIDE = 10
tot2 = tot3 = 0
for d in ["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09"]:
    snaps, rv = load_recording(Path(settings.snapshot_recording_dir) / f"snapshots-{d}.jsonl")
    candles, vix, notes = load_market_data(d, snaps, rv)
    res = asyncio.run(run_replay(snaps, candles, vix, ["S1_FADE_V2", "S1_FADE_V3"]))
    v2 = sorted([t for t in res.closed if t.strategy == "S1_FADE_V2"], key=lambda t: t.entry_time)
    v3 = sorted([t for t in res.closed if t.strategy == "S1_FADE_V3"], key=lambda t: t.entry_time)
    n2, n3 = sum(t.net_pnl for t in v2), sum(t.net_pnl for t in v3); tot2 += n2; tot3 += n3
    same = [a.entry_time[11:19] for a in v2] == [b.entry_time[11:19] for b in v3]
    print(f"{d}: V2 {len(v2)} trades {n2:+9,.0f} | V3 {len(v3)} trades {n3:+9,.0f} | diff {n3-n2:+8,.0f} | same entries: {same}")
    for b in v3:
        if b.exit_reason.startswith("bounce"):
            a = next((x for x in v2 if x.entry_time == b.entry_time), None)
            print(f"     {b.entry_time[11:19]} {b.strike:.0f}{b.option_type.value} entry {b.entry_price}: V3 {b.exit_reason} @ {b.exit_price} {b.exit_time[11:19]} net {b.net_pnl:+,.0f}"
                  + (f" | V2 {a.exit_reason} @ {a.exit_price} {a.exit_time[11:19]} net {a.net_pnl:+,.0f}" if a else " | (no V2 twin)"))
    if not same:
        print("     V2 entries:", [a.entry_time[11:19] for a in v2]); print("     V3 entries:", [b.entry_time[11:19] for b in v3])
print(f"TOTAL V2 {tot2:+,.0f} | V3 {tot3:+,.0f} | diff {tot3-tot2:+,.0f}")
