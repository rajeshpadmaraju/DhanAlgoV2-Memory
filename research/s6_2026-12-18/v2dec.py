import sys; sys.path.insert(0,"/private/tmp/claude-501/s/521206399689/scratchpad/s6")
from run import *
cfg.DAY_STOP_LOSS_PER_LOT=1000.0; tot={}
for d in DAYS:
    sn,v=rp.load_recording(path(d))
    if not v: continue
    r=asyncio.run(rp.run_replay(sn,rp.candles_from_snapshots(sn),v,["S6_IC_STRANGLE","S6_IC_STRANGLE_V2"]))
    for t in r.closed:
        tot.setdefault(t.strategy,[]).append(t.net_pnl); print(d[8:],t.strategy[-2:],t.entry_time[11:19],t.exit_time[11:19],t.exit_reason,round(t.net_pnl))
print({k:(len(v),round(sum(v))) for k,v in tot.items()})
