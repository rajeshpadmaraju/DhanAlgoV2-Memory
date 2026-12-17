import sys; sys.path.insert(0,"/private/tmp/claude-501/s/521206399689/scratchpad/s6")
from run import *
cfg.DAY_STOP_LOSS_PER_LOT=1000.0; IDS=list(cfg.S6_FAMILY_IDS); tot={k:[] for k in IDS}; REC="/private/tmp/claude-501/s/521206399689/scratchpad/s6/recs"
for d in DAYS:
    sn,v=rp.load_recording(path(d))
    if not v: continue
    r=asyncio.run(rp.run_replay(sn,rp.candles_from_snapshots(sn),v,IDS,recording_dir=REC)); row={}
    for t in r.closed: row[t.strategy]=round(t.net_pnl); tot[t.strategy].append(t.net_pnl)
    why={s["reason"] for s in r.signals if s["strategy"]==IDS[2] and ("gap" in s["reason"] or "event" in s["reason"])}
    print(d[8:],[row.get(k,"-") for k in IDS],why or "")
print({k:(len(v),round(sum(v))) for k,v in tot.items()})
