"""
Shared loader for the 15 Dec 2026 new-strategy research: all recorded days (1-14 Dec) from
data/server/recordings (scripts/remote.sh pull-data), engine replay with ticks and primed context.
Run from the backend folder: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this folder>/<script>.py
"""
import sys, gzip
R = __file__.rsplit("/", 2)[0]
sys.path[:0] = [R + "/adaptive_2026-12-10", R + "/profit_target_2026-12-10"]
import lib
from pathlib import Path
from app.modules.strategies.replay import load_recording, candles_from_snapshots
lib.REC = Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/research_recordings")   # local data/recordings + data/server/recordings (remote.sh pull-data), symlinked together
NEW = ["2026-12-11", "2026-12-14"]
lib.DAYS += NEW; lib.TICK_DAYS += NEW
for d in NEW:   # no Dhan candle cache for these days: 5m candles from the recorded spot
    s, v = load_recording(lib.REC / f"snapshots-{d}.jsonl"); lib._md[d] = (s, candles_from_snapshots(s), v)
import s8_backtest as b
cfg, D = lib.cfg, lib.DAYS
EXPIRY = {"2026-12-01", "2026-12-08"}
