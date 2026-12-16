"""2025: option-selling structures without any view. Grid of entry time, structure, stop, days to expiry."""
from sim import *
T=days(2025)
def one(x):
    z=day(x); o={}
    for t in (5,15,30,60,90,120,165,210,255):
        a=z.atm(t)
        st=z.px(z.C,t,a,0)+z.px(z.C,t,a,1)
        if np.isnan(st): continue
        S={"straddle":[(a,0,-1),(a,1,-1)],"fly200":[(a,0,-1),(a,1,-1),(a+200,0,1),(a-200,1,1)],"fly300":[(a,0,-1),(a,1,-1),(a+300,0,1),(a-300,1,1)],
           "condor100/300":[(a+100,0,-1),(a-100,1,-1),(a+300,0,1),(a-300,1,1)],"condor150/350":[(a+150,0,-1),(a-150,1,-1),(a+350,0,1),(a-350,1,1)],"strangle150":[(a+150,0,-1),(a-150,1,-1)]}
        for n,l in S.items():
            for sn,kw in (("hold",{}),("sl20%",dict(sl=.2*st)),("sl10%tp15%",dict(sl=.10*st,tp=.15*st))):
                r=trade(z,l,t,**kw); 
                if r: o[(n,sn,t)]=(r[0],z.dte,x)
            if n in("straddle","strangle150","fly300"):
                for s in (.25,.4):
                    for be in (False,True):
                        r=legwise(z,l,t,leg_sl=s,be=be)
                        if r: o[(n,f"leg{int(s*100)}{'be' if be else ''}",t)]=(r[0],z.dte,x)
    return o
if __name__=="__main__":
    R=pmap(one,T); keys=sorted({k for r in R for k in r},key=str); tab=[]
    for k in keys:
        v=[r[k] for r in R if k in r]; p=[a for a,_,_ in v]; tab.append((np.mean(p)/np.std(p)*len(p)**.5,k,v))
    print("configs",len(tab),"share with positive total",np.mean([a>0 for a,_,_ in tab]).round(2))
    print("mean t by structure/stop over entry times"); import collections
    c=collections.defaultdict(list); [c[k[:2]].append((a,np.mean([q[0] for q in v]))) for a,k,v in tab]
    for k,v in sorted(c.items(),key=lambda q:-np.mean([a for a,_ in q[1]])): print(f"  {k[0]:14s}{k[1]:12s} mean t {np.mean([a for a,_ in v]):+.2f} avg/trade {np.mean([b for _,b in v]):+6.0f}  by entry "+" ".join(f"{b:+.0f}" for _,b in v))
    tab.sort(key=lambda q:-q[0])
    for a,k,v in tab[:14]: print(stats([q[0] for q in v],f"{k}",[q[2] for q in v])," dte:"," ".join(f"{dt}:{np.mean([q[0] for q in v if q[1]==dt]):+.0f}" for dt in range(5)))
