"""Does the 1-minute history give the same answer as our own 30s recordings? 9 days with full recordings."""
import sys; sys.path.insert(0, __file__.rsplit("/",1)[0]); sys.path.insert(0, __file__.rsplit("/",2)[0]+"/new_strategies_2026-12-15")
import time; t0=time.time()
from hist import *; import hist
from base import lib, b as _b, load_recording, candles_from_snapshots as cfs
N="2026-12-15"; s,v=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s,cfs(s),v); lib.DAYS.append(N); lib.TICK_DAYS.append(N)
D=["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]
a=load("2026-12-14")[0]; r=lib.market("2026-12-14")[0]; R={x.ts[11:16]:x for x in r}; n=ok=0; e=[]
for x in a:
    y=R.get(x.ts[11:16])
    if y:
        for k,p in x.points.items():
            if k in y.points and abs(k-y.spot)<150: q=y.points[k]; n+=1; ok+=(p.pe_chg>0)==(q.pe_chg>0); e.append(abs(p.pe_chg-q.pe_chg)/max(abs(q.pe_chg),1))
print("sign of OI change agrees",round(ok/n,3),"median rel diff",round(sorted(e)[n//2],3),"pcr",a[200].pcr,R[a[200].ts[11:16]].pcr)
sp=[(p.ce_ask-p.ce_bid)/2/p.ce_ltp for x in r[::20] for p in x.points.values() if abs(p.strike-x.spot)<100 and p.ce_bid>0]; print("half spread near ATM, median",round(sorted(sp)[len(sp)//2],5))
IDS=["S8_ADAPTIVE","S15_HYBRID","S16_HYBRID_GROWTH","S17_STEADY_WALL","S1_FADE_V2","S1_FADE_V3","S1_FADE_V4","S10_CANDLE_BREAK","S9_OI_SURGE","S13_WRITER_FLOW","S7_EXPIRY_SCALP"]
h={x:run(x,IDS) for x in D}; o={x:lib.run(x,IDS,day_stop=1000) for x in D}
k=lambda t:(t.strike,t.option_type.value); sec=lambda t:d.datetime.fromisoformat(t.entry_time).timestamp()
for i in IDS:
    A=[t for x in D for t in h[x] if t.strategy==i]; O=[t for x in D for t in o[x] if t.strategy==i]
    m=sum(any(k(t)==k(u) and abs(sec(t)-sec(u))<=180 for u in A) for t in O)
    print(f"{i:18s} history {sum(t.net_pnl for t in A):+9,.0f} ({len(A):2d}) | recorded {sum(t.net_pnl for t in O):+9,.0f} ({len(O):2d}) | same trade {m}/{len(O)} | "+" ".join(f"{sum(t.net_pnl for t in h[x] if t.strategy==i)/1000:+.0f}/{sum(t.net_pnl for t in o[x] if t.strategy==i)/1000:+.0f}" for x in D))
print(round(time.time()-t0),"s")
