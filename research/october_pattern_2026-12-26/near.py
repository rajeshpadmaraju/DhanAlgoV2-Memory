import os,sys,pickle,numpy as np
os.environ["R_UNLOCK_2026"]=os.environ["FINDER_2026"]="1"
sys.path.insert(0,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/october_pattern_2026-12-26"); import swing as W; D,S=W.D,W.S
C=D.nifty("2022-01-01","2026-12-24"); names=[x for x in C if (~np.isnan(C[x][:,3])).sum()>=60]; CL={x:W.ff(C[x][:,3]) for x in names}; have=set(D.bench.ALL)
BASE=dict(th=.2,pb=.00035,start=60,end=286,step=15,stop=.30,kind="rule",delay=0,cost=0.0)
VAR={"base":{}, "turn 0.1%":dict(th=.1),"turn 0.15%":dict(th=.15),"turn 0.3%":dict(th=.3),"turn 0.4%":dict(th=.4),"pullback 4pt":dict(pb=.0002),"pullback 15pt":dict(pb=.0006),
 "start 09:45":dict(start=30),"start 10:45":dict(start=90),"start 11:15":dict(start=120),"last buy 12:30":dict(end=195),"stop 20%":dict(stop=.2),"stop 40%":dict(stop=.4),"stop 50%":dict(stop=.5),"no stop":dict(stop=.99),
 "1 min later":dict(delay=1),"3 min later":dict(delay=3),"cost +1% a side":dict(cost=.01),
 "CONTROL no pullback (buy at each read)":dict(kind="noPB"),"CONTROL opposite side":dict(kind="opp"),"CONTROL always CE":dict(kind="CE"),"CONTROL always PE":dict(kind="PE"),"CONTROL random side":dict(kind="rnd")}
def job(x):
    z=D.bench.Day(x)
    if z.dte>4: return []
    c=CL[x]; op=C[x][0,0] if not np.isnan(C[x][0,0]) else c[0]; avg=np.cumsum(c)/np.arange(1,376); exp=z.exp==x; P={}; out=[]
    def px(k,sd):
        if (k,sd) not in P:
            if z.ki(k) is None: P[(k,sd)]=None
            else:
                o,h,cc=D.filled(z,c,k,sd); lo=z.L[:,z.ki(k),sd]; P[(k,sd)]=(o,h,np.where(np.isnan(lo),np.minimum(o,cc),lo),cc)
        return P[(k,sd)]
    rng=np.random.default_rng(int(x.replace("-","")))
    for nm,v in VAR.items():
        p={**BASE,**v}; free=0; pnl=0
        def verdict(t):
            m=(c[t]/op-1)*100; s=c[t]-avg[t]; return (1 if m>0 else -1) if abs(m)>=p["th"] and m*s>0 else 0
        st=p["start"]; read=0
        for t in range(st,p["end"]):
            if (t-st)%p["step"]==0: read=verdict(t-1)
            if not read or t+1<free or pnl<=-S.DAY_STOP: continue
            if p["kind"]=="noPB":
                if (t-st)%p["step"]: continue
            elif abs(c[t]-avg[t])>c[t]*p["pb"] or read*(c[t]-c[t-2])<=0: continue
            sg={"opp":-read,"CE":1,"PE":-1,"rnd":int(rng.choice([1,-1]))}.get(p["kind"],read)
            e=t+1+p["delay"]
            if exp and e>=225: continue
            k=round(c[t]/50)*50; sd=0 if sg>0 else 1; q=px(k,sd)
            if q is None or np.isnan(q[0][e]) or q[0][e]<S.MIN_PREMIUM: continue
            xq,xp=W.sim(*q,e,dict(stop=p["stop"],arm=9,trail=.3,hold=999)); n=float(S.net_buy(q[0][e],xp,S.SLIP+p["cost"])); free=xq+S.PAUSE; pnl+=n
            out.append((nm,x,z.dte,e,sg,round(float(q[0][e]),1),round(float(xp),1),xq,n))
    return out
if __name__=="__main__":
    J=[x for i,x in enumerate(names) if i>=6 and x in have and (~np.isnan(C[x][:,3])).sum()>=370]
    T=[o for r in D.bench.pmap(job,J) for o in r]; pickle.dump((J,{x:D.bench.Day(x).dte for x in J},T),open("near.pkl","wb")); print(len(J),len(T))
