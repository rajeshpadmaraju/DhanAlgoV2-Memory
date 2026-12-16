"""Scalps on our own recordings: bought at the real ask, stop and target judged on every live tick, sold at a real bid (last price less the recorded half spread); against the same scalps on 1-minute bars."""
from sc import *; import gzip, bisect, collections
SETS=[(.03,.06,10),(.05,.05,10),(.05,.10,15),(.10,.05,15),(.10,.20,30)]
B0="/Users/rajesh/Developer/DhanAlgoBackendV2/data/"
def files(x): 
    for d_ in ("server/recordings/","recordings/"):
        a,b=B0+d_+f"snapshots-{x}.jsonl",B0+d_+f"ticks-{x}.csv.gz"
        if os.path.exists(a) and os.path.exists(b) and os.path.getsize(b)>1e5: return a,b
    return None
def one(x):
    f=files(x); S=[json.loads(l) for l in open(f[0])]; tk=collections.defaultdict(lambda:([],[]))
    for l in gzip.open(f[1],"rt"):
        p=l.split(",")
        try: a=int(p[0])/1000; v=float(p[2])
        except (ValueError,IndexError): continue
        tk[p[1]][0].append(a); tk[p[1]][1].append(v)
    o=[]; z=day(x) if x in ALL else None; step=20
    for s in S[::step]:
        h=s["ts"][11:16]
        if not "09:20"<=h<="14:45": continue
        e=d.datetime.fromisoformat(s["ts"]).timestamp(); P={p["strike"]:p for p in s["points"]}; k=round(s["spot"]/50)*50; p=P.get(k)
        if not p: continue
        for sd,nm in ((0,"ce"),(1,"pe")):
            bid,ask=p[nm+"_bid"],p[nm+"_ask"]; T=tk.get(str(p[nm+"_sid"]))
            if not bid or not ask or not T or ask<5: continue
            hs=(ask-bid)/2; i0=bisect.bisect_right(T[0],e)
            for c in SETS:
                sl,tp=ask*(1-c[0]),np.ceil(ask*(1+c[1])/.05-1e-9)*.05; res=None; i1=bisect.bisect_right(T[0],e+c[2]*60)
                for i in range(i0,i1):
                    v=T[1][i]
                    if v<=sl: res=(pnl(ask,v-hs),"S"); break
                    if v>=tp+.05: res=(pnl(ask,tp),"T"); break
                if res is None and i1>i0: res=(pnl(ask,T[1][i1-1]-hs),"M")
                if res: o.append((c,"tick",*res))
                if z is not None:
                    t=(int(h[:2])*60+int(h[3:]))-555; i=z.ki(k); r=scalp(z.O[:,i,sd],z.H[:,i,sd],z.L[:,i,sd],z.C[:,i,sd],t+1,*c) if i is not None else None
                    if r: o.append((c,"bar",r[0],r[2]))
    return o
if __name__=="__main__":
    D=[x for x in [f"2026-12-{q:02d}" for q in range(1,17)] if files(x)]; R=[q for r in pmap(one,D) for q in r]; print("days",len(D),D[0],D[-1])
    for c in SETS:
        for k in("tick","bar"): v=[q for q in R if q[0]==c and q[1]==k]; p=np.array([q[2] for q in v]); print(f"stop {c[0]:.0%} target {c[1]:.0%} {k:4s} n {len(v)} target hit {np.mean([q[3]=='T' for q in v]):.0%} stop hit {np.mean([q[3]=='S' for q in v]):.0%} avg {p.mean():+,.0f}")
