"""2025: midday trend following. Signal families x option structures x exits."""
from sim import *
T=days(2025); D=[day(x) for x in T]; RNG=np.array([np.ptp(z.s) for z in D])
def oiflow(z,t):
    b=np.abs(z.K-z.s[t])<=300; f=lambda q:np.nansum(np.nanmax(z.OI[max(q-5,0):q+1][:,b],axis=0),axis=0)
    a,e=f(t),f(3); return ((a[1]-e[1])-(a[0]-e[0]))/(a.sum()+1)
def sig(i,t,fam):
    z=D[i]; s=z.s; ar=RNG[i-14:i].mean(); dv=(s[t]-z.vwap[t])/ar; hi,lo=s[:t].max(),s[:t].min(); pos=(s[t]-lo)/max(hi-lo,1)
    prof=np.mean([abs(D[j].s[t]/D[j].s[0]-1) for j in range(i-14,i)]); nz=(s[t]/s[0]-1)
    if fam=="vwap": return np.sign(dv)*(abs(dv)>.12)
    if fam=="vwap+range": return np.sign(dv)*(abs(dv)>.12)*(pos>.8 if dv>0 else pos<.2)
    if fam=="vwap+range+oi": f=oiflow(z,t); return np.sign(dv)*(abs(dv)>.12)*(pos>.8 if dv>0 else pos<.2)*(f*dv>0)
    if fam=="vwap+oi": f=oiflow(z,t); return np.sign(dv)*(abs(dv)>.12)*(f*dv>0)
    if fam=="noise band": 
        base_u=max(s[0],D[i-1].s[374]); base_l=min(s[0],D[i-1].s[374]); return 1 if s[t]>base_u*(1+prof) else -1 if s[t]<base_l*(1-prof) else 0
    if fam=="noise+vwap+oi":
        f=oiflow(z,t); w=1 if nz>prof else -1 if nz<-prof else 0; return w*(dv*w>0)*(f*w>0)
    if fam=="new extreme": return 1 if s[t]>=hi else -1 if s[t]<=lo else 0
def struct(z,t,w,n):
    a=z.atm(t); c=0 if w>0 else 1; o=1-c; g=w*50
    return {"buy ATM":[(a,c,1)],"buy ITM200":[(a-4*g,c,1)],"debit 100":[(a-g,c,1),(a+g,c,-1)],"credit ATM/200":[(a,o,-1),(a-4*g,o,1)],"credit ITM100/200":[(a+2*g,o,-1),(a-4*g,o,1)],"future-like":[(a,c,1),(a,o,-1)]}[n]
FAM=["vwap","vwap+range","vwap+oi","vwap+range+oi","noise band","noise+vwap+oi","new extreme"]; ST=["buy ATM","buy ITM200","debit 100","credit ATM/200","credit ITM100/200","future-like"]
WIN={"10:15-11:00":(60,105),"11:00-13:15":(105,240),"13:15-14:30":(240,315)}
def one(i):
    o={}; z=D[i]
    for wn,(a,b) in WIN.items():
        for f in FAM:
            for t in range(a,b,5):
                w=int(sig(i,t,f))
                if w:
                    for n in ST:
                        for en,fn in (("close",None),("vwap",lambda z,q,w=w:(z.s[q]-z.vwap[q])*w<0)):
                            r=trade(z,struct(z,t,w,n),t,stop_fn=fn)
                            if r: o[(wn,f,n,en)]=(r[0],T[i],w,(z.s[min(r[1],374)]-z.s[min(t+1,374)])*w)
                    break
    return o
if __name__=="__main__":
    R=pmap(one,range(14,len(D)))
    for wn in WIN:
        for f in FAM:
            for en in("close","vwap"):
                l=[];m=0
                for n in ST:
                    v=[r[(wn,f,n,en)] for r in R if (wn,f,n,en) in r]; p=np.array([q[0] for q in v]); m=max(m,len(p)); l.append(f"{p.mean():+6.0f}({p.mean()/p.std()*len(p)**.5:+.1f})"); pts=np.mean([q[3] for q in v])
                print(f"{wn} {f:14s} exit {en:5s} n {m:3d} NIFTY pts {pts:+5.1f} | "+"  ".join(l))
    print("columns:",ST)
