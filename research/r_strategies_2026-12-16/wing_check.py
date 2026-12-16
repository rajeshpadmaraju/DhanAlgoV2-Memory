"""
R3 and the options that leave the data window (Dhan's history has only ATM +-10 strikes of each minute). sim.trade kept the last price seen.
Three ways to price a missing bought option: 'stale' (as tested until now), 'model' (log price extended in a straight line from the outermost
strike and the one 100 points inside it), 'zero' (worth 0.05: the worst case). Missing sold options: model, or the last price in 'zero'.
"""
from frozen import *; import bench, sim
def model(z,q,k,sd):
    c=z.C[q,:,sd]; ok=np.where(~np.isnan(c)&(c>0))[0]
    if len(ok)<4: return np.nan
    a=(ok[-1],ok[-3]) if sd==0 else (ok[0],ok[2])
    k1,k2=z.K[a[0]],z.K[a[1]]; p1,p2=c[a[0]],c[a[1]]
    if (sd==0 and k<=k1) or (sd==1 and k>=k1):
        deep=(sd==0 and k<z.K[ok[0]]) or (sd==1 and k>z.K[ok[-1]])     # left the window on the in-the-money side: intrinsic value + the other side's price
        if not deep: return np.nan                                     # inside the window: only a missing print
        o=model(z,q,k,1-sd); return max(0.,(z.s[q]-k) if sd==0 else (k-z.s[q]))+(0. if np.isnan(o) else o)
    s=(np.log(p2)-np.log(p1))/abs(k2-k1); return max(.05,min(p1,np.exp(np.log(p1)-s*abs(k-k1))))
def trade_m(z,legs,t,t_out,sl,mode):
    en=fill(z,legs,t+1,True)
    if en is None: return None
    g=np.array([l[2] for l in legs]); last=en.copy(); seen=np.full(len(legs),t+1); why="time"; gone=False
    def mark(q,arr):
        p=np.empty(len(legs))
        for i,(k,sd,s) in enumerate(legs):
            j=z.ki(k); v=arr[q,j,sd] if j is not None else np.nan
            if not np.isnan(v): last[i]=v; seen[i]=q; p[i]=v; continue
            out=model(z,q,k,sd) if mode!="stale" else np.nan
            if np.isnan(out): p[i]=last[i]                                 # still in the window, no print this minute
            elif mode=="model": p[i]=out
            else: p[i]=.05 if s>0 else last[i]
        return p
    q=t+1
    for q in range(t+1,t_out+1):
        if ((mark(q,z.C)-en)*g).sum()<=-sl: why="stop"; break
    e=min(q+1,374); p=mark(e,z.O); ex=np.array([slip(v,-s) for v,s in zip(p,g)])
    return settle(legs,en,ex),q+1,why,int(any(e-x>10 for x in seen))
def one(x):
    i=IX[x]; z=day(x)
    if i<16: return None
    t,n,w,sl,e=BASE["R3"]; a=z.atm(t); st=z.px(z.C,t,a,0)+z.px(z.C,t,a,1); return {m:trade_m(z,cond(a,n,w),t,e,sl*st,m) for m in("stale","model","zero")}
if __name__=="__main__":
    T=[x for y in range(2022,2027) for x in days(y)]
    for c in (.005,.002):
        bench.SLIP=c; R=pmap(one,T); print(f"=== cost {c:.1%} per fill; days with a leg outside the data at the exit: {np.mean([r['stale'][3] for r in R if r and r['stale']]):.0%}")
        for m in ("stale","model","zero"):
            v=[(r[m][0],x) for r,x in zip(R,T) if r and r[m]]; o=[a for a,x in v if x[:4]!="2025"]
            print(stats(o,f"  {m}: 2022-24 + 2026")+" | "+" ".join(f"{y} {sum(a for a,x in v if x[:4]==y)/1000:+.0f}k" for y in("2022","2023","2024","2025","2026")))
