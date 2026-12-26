import os,sys,pickle,datetime as dt,numpy as np,statistics as st,collections
os.environ["R_UNLOCK_2026"]=os.environ["FINDER_2026"]="1"
F="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/strategy_finder"; sys.path.insert(0,F)
import data as D, simulate as S
S0="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/october_pattern_2026-12-26"
TWO=("2026-10-19","2026-10-26")
C=D.nifty("2022-01-01","2026-11-30"); names=[x for x in C if (~np.isnan(C[x][:,3])).sum()>=60]
def ff(v):
    v=v.copy()
    for i in range(1,len(v)):
        if np.isnan(v[i]): v[i]=v[i-1]
    return v
CL={x:ff(C[x][:,3]) for x in names}; have=set(D.bench.ALL)
EX={"S11 exit":dict(stop=.12,arm=.08,trail=.08,hold=30),"let it run":dict(stop=.20,arm=0,trail=.20,hold=999),"to 15:10":dict(stop=.30,arm=9,trail=.3,hold=999)}
def sim(o,h,l,c,e,x):
    p=S.worse(o[e],1,S.SLIP); stop=p*(1-x["stop"]); peak=p; end=min(e+x["hold"],355)
    for q in range(e,end):
        if o[q]<=stop and q>e: return q,o[q]
        if l[q]<=stop: return q,min(stop,o[q]) if q>e else stop
        peak=max(peak,c[q])   # the engine moves its trailing stop on the 30 s check, not on every tick
        if peak>=p*(1+x["arm"]): stop=max(stop,peak*(1-x["trail"]))
    return end,o[end]
def job(a):
    i,x=a; c=CL[x]; op=C[x][0,0] if not np.isnan(C[x][0,0]) else c[0]; pc=CL[names[i-1]][-1]; swing=(pc/CL[names[i-6]][-1]-1)*100
    z=D.bench.Day(x); avg=np.cumsum(c)/np.arange(1,376); expiry=z.exp==x; P={}
    def px(k,sd):
        if (k,sd) not in P:
            if z.ki(k) is None: P[(k,sd)]=None
            else:
                o,h,cc=D.filled(z,c,k,sd); lo=z.L[:,z.ki(k),sd]; lo=np.where(np.isnan(lo),np.minimum(o,cc),lo); P[(k,sd)]=(o,h,lo,cc)
        return P[(k,sd)]
    out=[]
    def verdict(t):
        m=(c[t]/op-1)*100; s=c[t]-avg[t]; return (1 if m>0 else -1) if abs(m)>=.2 and m*s>0 else 0
    v1115=verdict(119); fwd=v1115*(c[355]-c[119]) if v1115 else None
    for mode in("11:15 once","any time"):
        reads={t:verdict(t) for t in range(59,286,15)}
        for en,ex in EX.items():
            free=0; pnl=0
            for t in range(120 if mode=="11:15 once" else 60,286):
                v=v1115 if mode=="11:15 once" else reads[59+((t-60)//15)*15]
                if not v or t+1<free or pnl<=-S.DAY_STOP or (expiry and t+1>=225): continue
                if abs(c[t]-avg[t])>c[t]*.00035 or v*(c[t]-c[t-2])<=0: continue
                k=round(c[t]/50)*50; sd=0 if v>0 else 1; q=px(k,sd)
                if q is None or np.isnan(q[0][t+1]) or q[0][t+1]<S.MIN_PREMIUM: continue
                xq,xp=sim(*q,t+1,ex); n=float(S.net_buy(q[0][t+1],xp)); free=xq+S.PAUSE; pnl+=n
                out.append((x,mode,en,t+1,v,round(float(q[0][t+1]),1),round(float(xp),1),xq,n,float(v*(c[min(t+61,374)]-c[t+1])),float(v*(c[355]-c[t+1]))))
    r2=np.nanmax(C[x][:120,1])-np.nanmin(C[x][:120,2]); a=z.ki(round(c[119]/50)*50); iv=float(np.nanmean(z.IV[119,a])) if a is not None else np.nan
    oi=np.nansum(z.OI[119],0); oi0=np.nansum(z.OI[5],0)
    return x,swing,v1115,fwd,float(r2/op*100),iv,float(oi[1]/oi[0]),float(oi0[1]/oi0[0]),z.dte,out
if __name__=="__main__":
    J=[(i,x) for i,x in enumerate(names) if i>=6 and x in have and (~np.isnan(C[x][:,3])).sum()>=370]
    R=D.bench.pmap(job,J); pickle.dump(R,open(S0+"/swing.pkl","wb")); print(len(R),"days",R[0][0],R[-1][0])
