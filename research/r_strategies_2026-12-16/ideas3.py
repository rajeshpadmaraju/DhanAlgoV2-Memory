"""2025: more entry ideas, each as a small family (so that one lucky setting shows)."""
from sim import *; from trend1 import sig, RNG, struct
T=days(2025); D=[day(x) for x in T]; CL=np.array([z.s[374] for z in D])
def spread(z,t,w,near,wid):   # sell the option on the side the market should NOT go; w=+1: sell put spread
    a=z.atm(t); o=1 if w>0 else 0; return [(a-w*near,o,-1),(a-w*(near+wid),o,1)]
def one(i):
    z=D[i]; s=z.s; ar=RNG[i-14:i].mean(); o=[]; add=lambda k,r:o.append((k,r[0],T[i])) if r else None
    # A late fade: after 14:00, the last 30 min moved > x of the usual range -> bet on reversal until 15:15
    for x in (.15,.25,.35):
        for t in range(285,321,5):
            m=(s[t]-s[t-30])/ar
            if abs(m)>x:
                w=-int(np.sign(m)); add(("late fade",x,"buy ITM100"),trade(z,[(z.atm(t)-w*100,0 if w>0 else 1,1)],t)); add(("late fade",x,"credit 50/200"),trade(z,spread(z,t,w,0,200),t)); break
    # B fade the 2-week run, whole day
    for N in (10,14,20):
        m=(CL[i-1]-CL[i-1-N])/ar
        for x in (.5,1.5):
            if abs(m)>x:
                w=-int(np.sign(m))
                for t in (5,30): add(("fade run",N,x,"credit 0/200",t),trade(z,spread(z,t,w,0,200),t)); add(("fade run",N,x,"credit 100/300",t),trade(z,spread(z,t,w,100,200),t)); add(("fade run",N,x,"buy ITM200",t),trade(z,[(z.atm(t)-w*200,0 if w>0 else 1,1)],t))
                r=sig(i,120,"vwap+range")
    # C premium breakout: the ATM option (fixed at 09:45) makes a new day high with volume x usual after 10:00, trail
    k=z.atm(30)
    for vm in (1.5,2.5):
        for lastt in (150,300):
            done=False
            for t in range(45,lastt):
                for sd in (0,1):
                    ix=z.ki(k); c=z.C[:t+1,ix,sd]; v=z.V[:t+1,ix,sd]
                    if c[t]>=np.nanmax(z.H[:t,ix,sd]) and v[t]>vm*np.nanmean(v[:t]) and z.OI[t,ix,sd]<np.nanmax(z.OI[:t,ix,sd]):   # new high + volume + sellers leaving
                        add(("premium breakout",vm,lastt,"stop20 close"),trade(z,[(k,sd,1)],t,sl=.2*c[t])); add(("premium breakout",vm,lastt,"stop20 target40"),trade(z,[(k,sd,1)],t,sl=.2*c[t],tp=.4*c[t])); done=True; break
                if done: break
    # D opening range breakout with volume
    for n in (15,30,60):
        h,l=s[:n].max(),s[:n].min()
        for t in range(n,180):
            w=1 if s[t]>h else -1 if s[t]<l else 0
            if w and z.vol[t]>1.2*np.mean(z.vol[max(0,t-30):t]):
                add(("range breakout",n,"buy ATM stop mid"),trade(z,[(z.atm(t),0 if w>0 else 1,1)],t,stop_fn=lambda z,q:(z.s[q]-(h+l)/2)*w<0)); add(("range breakout",n,"credit 0/200 stop mid"),trade(z,spread(z,t,w,0,200),t,stop_fn=lambda z,q:(z.s[q]-(h+l)/2)*w<0)); break
    # E midday trend, sell the option on the other side (naked/with wing) with stop when the move is given back
    for th in (.08,.12,.2):
        for rg in (.7,.85):
            for a,b in ((105,180),(105,240),(135,240)):
                for t in range(a,b,5):
                    dv=(s[t]-z.vwap[t])/ar; lo,hi=s[:t].min(),s[:t].max(); p=(s[t]-lo)/max(hi-lo,1)
                    if abs(dv)>th and (p>rg if dv>0 else p<1-rg):
                        w=int(np.sign(dv)); op=s[0]
                        for nm,l in (("sell ATM wing200",spread(z,t,w,0,200)),("sell ATM wing400",spread(z,t,w,0,400)),("sell ITM100 wing400",spread(z,t,w,-100,400))):
                            add(("midday trend",th,rg,(a,b),nm,"close"),trade(z,l,t)); add(("midday trend",th,rg,(a,b),nm,"half range stop"),trade(z,l,t,stop_fn=lambda z,q,w=w,e=s[t]:(z.s[q]-e)*w<-.35*ar))
                        break
    # F calm day: by t the range is small and NIFTY hugs VWAP -> sell straddle with wings
    for t in (90,120,165):
        if np.ptp(s[:t+1])<.55*ar and abs(s[t]-z.vwap[t])<.15*ar:
            a=z.atm(t); st=z.px(z.C,t,a,0)+z.px(z.C,t,a,1); 
            for wg in (200,400): add(("calm day",t,f"fly{wg}"),trade(z,[(a,0,-1),(a,1,-1),(a+wg,0,1),(a-wg,1,1)],t,sl=.25*st))
    return o
if __name__=="__main__":
    R=pmap(one,range(21,len(D))); c={}
    for r in R:
        for k,p,x in r: c.setdefault(k,[]).append((p,x))
    for k in sorted(c,key=str): print(stats([p for p,_ in c[k]]," ".join(map(str,k)),[x for _,x in c[k]]))
