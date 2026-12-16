"""What a short stop and a short target give WITHOUT any signal: buy the at-the-money CE and PE every 10 minutes, every day, five years."""
from sc import *; import collections
CB=[(.02,.02),(.02,.04),(.03,.03),(.03,.06),(.05,.025),(.05,.05),(.05,.10),(.10,.03),(.10,.05),(.10,.10),(.10,.20)]
def one(x):
    z=day(x); o=[]
    for t in range(5,335,10):
        k=z.atm(t); i=z.ki(k)
        if i is None: continue
        for sd in (0,1):
            a=[v[:,i,sd] for v in (z.O,z.H,z.L,z.C)]
            for c in CB:
                r=scalp(*a,t+1,*c,15)
                if r: o.append((c,r[0],r[2],r[3],r[1]))
    return o
if __name__=="__main__":
    R=collections.defaultdict(list); [R[c].append(q) for r in pmap(one,DAYS5) for c,*q in r]
    print("stop / target | trades | target hit | stop hit | neither in 15 min | win rate needed | average per trade | before costs | bars touching both")
    for c in CB:
        v=R[c]; n=len(v); p=np.array([q[0] for q in v]); T=p[[q[1]=="T" for q in v]]; S=p[[q[1]=="S" for q in v]]; need=-S.mean()/(T.mean()-S.mean())
        print(f"{c[0]:.0%} / {c[1]:.1%} | {n} | {sum(q[1]=='T' for q in v)/n:.0%} | {sum(q[1]=='S' for q in v)/n:.0%} | {sum(q[1]=='M' for q in v)/n:.0%} | win {T.mean():+,.0f} loss {S.mean():+,.0f} needs {need:.0%} of decided, got {len(T)/(len(T)+len(S)):.0%} | {p.mean():+,.0f} | both {sum(q[2] for q in v)/n:.1%} | {np.mean([q[3] for q in v]):.0f} min")
