"""Signals of day x on the option prices of another day y with the same days to expiry. Best t of the ~60 combinations looked at."""
import os,sys,pickle,numpy as np,datetime as dt,multiprocessing as mp,time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/october_pattern_2026-12-26"); import swing as W; D,S=W.D,W.S
R=pickle.load(open("swing.pkl","rb")); C=W.C; CL=W.CL; TWO=W.TWO; EX=W.EX
R=[r for r in R if r[0] not in TWO]; X=[r[0] for r in R]; DTE=np.array([r[8] for r in R]); SW=np.array([r[1] for r in R]); MON=np.array([dt.date.fromisoformat(x).weekday()==0 for x in X])
F2=np.array([r[4] for r in R]); WIDE=np.array([i>=20 and F2[i]>=1.2*F2[i-20:i].mean() for i in range(len(R))])
def signals(x):
    c=CL[x]; op=C[x][0,0] if not np.isnan(C[x][0,0]) else c[0]; avg=np.cumsum(c)/np.arange(1,376)
    def vd(t):
        m=(c[t]/op-1)*100; s=c[t]-avg[t]; return (1 if m>0 else -1) if abs(m)>=.2 and m*s>0 else 0
    near=np.abs(c-avg)<=c*.00035; turn=np.r_[0,0,c[2:]-c[:-2]]; o=[]
    for md in(0,1):
        L=[]
        for t in range(60 if md else 120,286):
            v=vd(59+((t-60)//15)*15) if md else vd(119)
            if v and near[t] and v*turn[t]>0: L.append((t,v))
        o.append(L)
    return o
SG=[signals(x) for x in X]; _P={}
def prices(y):
    """outcomes by minute and side for day y: net and exit for each exit rule, computed when needed"""
    if y not in _P: _P[y]=(D.bench.Day(y),{}, {})
    return _P[y]
def one(y,t,v,en):
    z,P,O=prices(y); key=(t,v,en)
    if key in O: return O[key]
    c=CL[y]; k=round(c[t]/50)*50; sd=0 if v>0 else 1
    if (k,sd) not in P:
        if z.ki(k) is None: P[(k,sd)]=None
        else:
            o,h,cc=D.filled(z,c,k,sd); lo=z.L[:,z.ki(k),sd]; P[(k,sd)]=(o,h,np.where(np.isnan(lo),np.minimum(o,cc),lo),cc)
    q=P[(k,sd)]; r=None
    if q is not None and not np.isnan(q[0][t+1]) and q[0][t+1]>=S.MIN_PREMIUM:
        xq,xp=W.sim(*q,t+1,EX[en]); r=(float(S.net_buy(q[0][t+1],xp)),xq)
    O[key]=r; return r
def best(on):
    n=len(X); out=[]; 
    for md in(0,1):
        for en in EX:
            tot=np.zeros((3,n))                                   # against / with / none
            for i in range(n):
                free=0; pnl=0
                for t,v in SG[i][md]:
                    if t+1<free or pnl<=-S.DAY_STOP or (DTE[i]==0 and t+1>=225): continue
                    r=one(X[on[i]],t,v,en)
                    if r is None: continue
                    free=r[1]+S.PAUSE; pnl+=r[0]; tot[2 if abs(SW[i])<1.5 else 0 if SW[i]*v<0 else 1,i]+=r[0]
            A=tot[0]; a=tot.sum(0); NE=DTE<=1
            for v in(A,tot[1],tot[2],A*WIDE,A*NE,A*(DTE==0),A*MON,A*WIDE*NE,a,a*NE): out.append(v.mean()/v.std(ddof=1)*n**.5 if v.std()>0 else 0)
    return max(out),out[-1]
def job(seed):
    if seed<0: return best(np.arange(len(X)))
    g=np.random.default_rng(seed); on=np.arange(len(X))
    for k in np.unique(DTE): i=np.nonzero(DTE==k)[0]; on[i]=g.permutation(i)
    return best(on)
if __name__=="__main__":
    t0=time.time(); print("real: best t %.2f, near-expiry rule t %.2f"%job(-1),round(time.time()-t0,1),"s",flush=True)
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as ex: L=np.array(list(ex.map(job,range(200))))
    print(f"shuffled days ({time.time()-t0:.0f} s): best t of the search, median {np.median(L[:,0]):.2f}, 95% below {np.quantile(L[:,0],.95):.2f}; share at or above the real one {np.mean(L[:,0]>=job(-1)[0]):.1%}; near-expiry rule alone: median {np.median(L[:,1]):.2f}, share >= real {np.mean(L[:,1]>=job(-1)[1]):.1%}")
