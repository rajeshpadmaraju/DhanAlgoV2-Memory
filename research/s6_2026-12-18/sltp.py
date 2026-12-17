from run import *
import numpy as np, multiprocessing as mp
from datetime import datetime
from app.modules.strategies.context import MarketContext
STOPS=[2.0,.10,.15,.20,.25,.30,.40,.50,.75,1.0]; TG=[.5,.05,.10,.15,.20,.25,.30]; COST=[.015,.0025]
def day1(d):
    sn,v=rp.load_recording(path(d)); out={}
    if not v: return d,out
    sn=[s for s in sn if "09:40"<=s.ts[11:16]<="14:33"]
    for c in COST:
        cfg.SLIPPAGE_PCT_S6_SHORT=cfg.SLIPPAGE_PCT_S6_LONG=c
        for s in STOPS:
            for t in TG:
                cfg.SL_DEBIT_MULTIPLIER=s; cfg.PROFIT_TARGET_PCT=t
                r=asyncio.run(rp.run_replay(sn,[],v,["S6_IC_STRANGLE"])); assert not r.open_trades
                out[c,s,t]=[(x.entry_time[11:19],x.exit_time[11:19],x.exit_reason,round(x.net_pnl)) for x in r.closed]
    return d,out
if __name__=="__main__":
    with mp.get_context("fork").Pool(8) as p: R=p.map(day1,DAYS,chunksize=1)
    pickle.dump(R,open("/private/tmp/claude-501/s/521206399689/scratchpad/s6/sltp.pkl","wb"))
    for c in COST:
        for mode in("first trade only","with re-entry"):
            print(f"\n== cost {c} | {mode} | total (worst day); rows stop, columns target {['none' if t==.5 else t for t in TG]}")
            for s in STOPS:
                row=[]
                for t in TG:
                    dd=[sum(x[3] for x in (o[c,s,t][:1] if mode[0]=="f" else o[c,s,t])) for _,o in R if o]; row.append(f"{sum(dd):+7d} ({min(dd):+d})")
                print("none" if s==2 else s,row)
    for k in [(.015,2.0,.5),(.015,.2,.5),(.015,.3,.5),(.015,.5,.5),(.015,2.0,.10),(.015,2.0,.15),(.015,.2,.15),(.015,.3,.1),(.015,.3,.15),(.015,.5,.15)]:
        print(k,[(d[8:],o[k]) for d,o in R if o and o[k]])
