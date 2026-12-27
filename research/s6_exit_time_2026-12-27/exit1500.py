import os,sys,asyncio,json,dataclasses,pickle
os.environ["TZ"]="Asia/Kolkata"
B="/Users/rajesh/Developer/DhanAlgoBackendV2"; os.chdir(B); sys.path.insert(0,B)
import logging; logging.disable(logging.CRITICAL)
from pathlib import Path
from app.modules.strategies import replay as rp, config as cfg
from app.modules.strategies.s6_ic_strangle import position_monitor as pm
cfg.TRADE_LOTS_OVERRIDE=10; cfg.ENFORCE_STRATEGY_LIMITS=False; cfg.DAY_STOP_LOSS_PER_LOT=1000.0
BASE=cfg.S6_PARAMS
DAYS=["2026-12-%02d"%d for d in (1,2,3,4,7,8,9,10,11,14,15,16,17,18,21,22,23,24)]
EXITS=[14*60+30,14*60+45,15*60,15*60+15]
def path(d):
    p=Path(f"data/server/recordings/snapshots-{d}.jsonl"); return p if p.exists() else Path(f"data/recordings/snapshots-{d}.jsonl")
def run(snaps,vix,m):
    cfg.S6_PARAMS=dataclasses.replace(BASE,hard_exit_minute=m)
    r=asyncio.run(rp.run_replay(snaps,rp.candles_from_snapshots(snaps),vix,["S6_IC_STRANGLE"]))
    cfg.S6_PARAMS=BASE
    return r
out=[]
for d in DAYS:
    snaps,vix=rp.load_recording(path(d))
    if not vix:
        c=Path(f"data/replay_cache/{d}-21-1m.json"); vix=[(b["start"]+60,b["close"]) for b in json.loads(c.read_text())] if c.exists() else []
    print(f"\n{d} n={len(snaps)} {snaps[0].ts[11:19]}-{snaps[-1].ts[11:19]} exp={snaps[0].expiry}")
    res={}
    for m in EXITS:
        r=run(snaps,vix,m); res[m]=r
        for t in r.closed+r.open_trades:
            sx=next((s.spot for s in snaps if s.ts>=(t.exit_time or "9")),None)
            print(f"  exit@{m//60}:{m%60:02d}",t.entry_time[11:19],t.signal_type,t.lots,"CE",t.short_ce_strike,t.short_ce_entry_ltp,"PE",t.short_pe_strike,t.short_pe_entry_ltp,"cr",t.entry_price,"->",t.exit_price,(t.exit_time or "OPEN")[11:19],t.exit_reason,"spotE",t.spot_at_entry,"spotX",sx,"vix",t.vix_at_entry,t.vix_at_exit,"gross",t.gross_pnl,"ch",round(t.charges or 0,2),"net",round(t.net_pnl or 0,2),"peak",t.peak_pnl_rupees)
    # path of the open position between 14:30 and 15:00 (as a market close would fill)
    r=res[15*60]
    for t in r.closed:
        pts=[(s.ts[11:16],pm.compute_s6_pnl(t,s,exit_fill=True)["pnl_rupees"],s.spot) for s in snaps if t.entry_time<=s.ts and "14:30"<=s.ts[11:16]<="15:00" and s.ts<=t.exit_time]
        if pts:
            lo=min(pts,key=lambda x:x[1]); hi=max(pts,key=lambda x:x[1])
            print("   14:30-15:00 gross path: low",lo,"high",hi,"every 5 min",[(a,round(b)) for a,b,_ in pts[::10]])
    out.append((d,{m:[(t.entry_time,t.exit_time,t.exit_reason,t.entry_price,t.exit_price,t.gross_pnl,t.charges,t.net_pnl,t.short_ce_strike,t.short_pe_strike,t.spot_at_entry) for t in res[m].closed] for m in EXITS},[(s.ts[11:19],s.spot) for s in snaps]))
pickle.dump(out,open("/private/tmp/claude-501/s/442409780536/scratchpad/s6exit/out.pkl","wb"))
for m in EXITS:
    v=[x[7] for _,o,_ in out for x in o[m]]
    print(m//60,m%60,"trades",len(v),"won",sum(1 for x in v if x>0),"net",round(sum(v)))
