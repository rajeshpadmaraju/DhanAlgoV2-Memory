import os,sys,asyncio,re,collections
os.environ["TZ"]="Asia/Kolkata"
B="/Users/rajesh/Developer/DhanAlgoBackendV2"; os.chdir(B); sys.path.insert(0,B)
import logging; logging.disable(logging.CRITICAL)
from pathlib import Path
from app.modules.strategies import replay as rp, config as cfg
cfg.TRADE_LOTS_OVERRIDE=10; cfg.ENFORCE_STRATEGY_LIMITS=False; cfg.DAY_STOP_LOSS_PER_LOT=1000.0
for d in (18,21,22,23,24):
    sn,v=rp.load_recording(Path(f"data/server/recordings/snapshots-2026-12-{d}.jsonl"))
    r=asyncio.run(rp.run_replay(sn,rp.candles_from_snapshots(sn),v,["S6_IC_STRANGLE"]))
    c=collections.Counter(re.sub(r"-?\d+\.\d+","#",s["reason"]) for s in r.signals if s["state"]=="rejected")
    ex=[s["reason"] for s in r.signals if s["state"]=="rejected"][:1]
    print(d,len(r.closed),len(r.open_trades),c.most_common(4),ex,"vix",v[0][1] if v else None,v[-1][1] if v else None)
