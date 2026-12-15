"""Only decisions at a minute's end (fresh close), no 30s-old prices: 1 snapshot per minute, filled at the NEXT minute's open."""
import sys,pickle,statistics as st,bisect; sys.path.insert(0, __file__.rsplit("/",1)[0])
import hist; from hist import *; from concurrent.futures import ProcessPoolExecutor
U=[x for x in DAYS if x<"2026-12"]
def line(n,v): 
    if len(v)>2: print(f"  {n:36s} n {len(v):4d} won {sum(a>0 for a in v)/len(v):4.0%} avg {sum(v)/len(v):+7.0f} total {sum(v):+11,.0f} t {st.mean(v)/st.stdev(v)*len(v)**.5:+.1f}",flush=True)
ORIG=hist.load
def fresh(day):
    sn,b=ORIG(day); out=[]
    for s in sn:
        if s.ts[17:19]=="00": out.append(s)
    return out,b
def one(x):
    hist.load=fresh; keep=(cfg.ENGINE_INTERVAL_SEC,); cfg.ENGINE_INTERVAL_SEC=60
    _,b=ORIG(x); o=[]
    for t in hist.run(x,["S7_EXPIRY_SCALP","S10_CANDLE_BREAK"],use_ticks=True):
        e=int(d.datetime.fromisoformat(t.entry_time).timestamp()); f=int(d.datetime.fromisoformat(t.exit_time).timestamp())//60*60; v=b[t.security_id]
        B={z[0]:z for z in v}; eb=B.get(e); xb=B.get(f)
        eo=eb[1]*1.0012 if eb else None
        o.append((t.strategy,t.net_pnl,None if eo is None else t.net_pnl-(eo-t.entry_price)*t.quantity,t.entry_price,eo))
    return x,o
if __name__=="__main__":
    with ProcessPoolExecutor(8) as p: r=dict(p.map(one,U,chunksize=4))
    for s in ("S7_EXPIRY_SCALP","S10_CANDLE_BREAK"):
        A=[z for x in U for z in r[x] if z[0]==s]; print(s,"decided once a minute on fresh prices")
        line("paper fill (ask + 0.5%)",[z[1] for z in A]); g=[z for z in A if z[2] is not None]; line("filled at the next minute's open",[z[2] for z in g])
        print("   next open against the signal price: mean",f"{st.mean(z[4]/z[3]-1 for z in g):+.2%}")
        q={}
        for x in U:
            for z in r[x]:
                if z[0]==s and z[2] is not None: q.setdefault(x[:4]+"Q"+str((int(x[5:7])-1)//3+1),[]).append(z[2])
        print("  ",{k:f"{sum(v):+,.0f} ({len(v)})" for k,v in q.items()})
        for c in (1,2,3): line(f"next open +{c}% worse",[z[2]-z[3]*c/100*(325 if False else 650) for z in g])
    pickle.dump(r,open(CACHE+"/../fresh.pkl","wb"))
