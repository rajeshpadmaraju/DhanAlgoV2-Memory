"""2025: neighbourhoods of the four surviving families."""
from sim import *; from multi1 import hold; from trend1 import RNG
T=days(2025); D=[day(x) for x in T]; CL=np.array([z.s[374] for z in D])
def cond(a,n,w): return [(a+n,0,-1),(a-n,1,-1),(a+n+w,0,1),(a-n-w,1,1)]
def eve(arg):
    i,dt=arg; o=[]; j=i+1
    if D[i].dte!=dt or j>=len(D) or D[j].exp!=D[i].exp: return o
    for t in (285,315,345,365):
        a=D[i].atm(t)
        for n,w in ((100,200),(150,200),(200,200),(250,200),(200,300),(250,250),(300,200)):
            for te in (3,15,30,60,90,120):
                for sl in (None,):
                    r=hold(i,t,cond(a,n,w),j,te)
                    if r is not None: o.append(((dt,t,n,w,te),r,T[i]))
    return o
def rest(i):
    z=D[i]; s=z.s; ar=RNG[i-14:i].mean(); o=[]; add=lambda k,r:o.append((k,r[0],T[i],z.dte)) if r else None
    # morning sell with wings, stop on the whole position
    for t in (5,10,15):
        a=z.atm(t); st=z.px(z.C,t,a,0)+z.px(z.C,t,a,1)
        for n in (100,150,200):
            for w in (200,300,350):
                if n+w>500: continue
                for sl in (.15,.2,.3,None):
                    for te in (330,360): add(("morning",t,n,w,sl,te),trade(z,cond(a,n,w),t,t_out=te,sl=sl and sl*st))
    # fade run combined with confirmation
    for N in (10,12,14,16):
        m=(CL[i-1]-CL[i-1-N])/ar
        for x in (1.0,1.5,2.0):
            if abs(m)>x:
                w=-int(np.sign(m))
                for t in (15,30,45):
                    for c in ("any","vwap agrees"):
                        if c!="any" and (s[t]-z.vwap[t])*w<=0: continue
                        a=z.atm(t); sd=1 if w>0 else 0
                        for nr,wg in ((0,200),(50,300),(100,300),(0,400)):
                            add(("run",N,x,t,c,nr,wg),trade(z,[(a-w*nr,sd,-1),(a-w*(nr+wg),sd,1)],t))
    return o
def table(R,head):
    c={}
    for r in R:
        for q in r: c.setdefault(q[0],[]).append(q[1:])
    return c
if __name__=="__main__":
    for dt in (1,2):
        c=table(pmap(eve,[(i,dt) for i in range(len(D))]),""); tab=[(np.mean([q[0] for q in v])/np.std([q[0] for q in v])*len(v)**.5,k,v) for k,v in c.items()]
        print("== eve dte",dt,"configs",len(tab),"positive",np.mean([np.mean([q[0] for q in v])>0 for _,_,v in tab]).round(2))
        for pos,nm in ((1,"entry"),(2,"distance"),(3,"wing"),(4,"exit minute")):
            print(nm," ".join(f"{x}: avg {np.mean([np.mean([q[0] for q in v]) for _,k,v in tab if k[pos]==x]):+.0f} t {np.mean([a for a,k,_ in tab if k[pos]==x]):+.1f};" for x in sorted({k[pos] for _,k,_ in tab})))
        for a,k,v in sorted(tab,key=lambda q:-q[0])[:6]: print(stats([q[0] for q in v],str(k),[q[1] for q in v]))
        for k in ((dt,365,150,200,60),(dt,365,200,200,60),(dt,365,200,300,60)): print("  ref",stats([q[0] for q in c[k]],str(k),[q[1] for q in c[k]]))
    c=table(pmap(rest,range(21,len(D))),"")
    for fam,ps in (("morning",(("entry",1),("dist",2),("wing",3),("stop",4),("exit",5))),("run",(("N",1),("x",2),("entry",3),("confirm",4),("near",5),("wing",6)))):
        tab=[(np.mean([q[0] for q in v])/np.std([q[0] for q in v])*len(v)**.5,k,v) for k,v in c.items() if k[0]==fam]
        print("==",fam,len(tab),"positive",np.mean([np.mean([q[0] for q in v])>0 for _,_,v in tab]).round(2))
        for nm,pos in ps: print(nm," ".join(f"{x}: avg {np.mean([np.mean([q[0] for q in v]) for _,k,v in tab if k[pos]==x]):+.0f} t {np.mean([a for a,k,_ in tab if k[pos]==x]):+.1f};" for x in sorted({k[pos] for _,k,_ in tab},key=str)))
        for a,k,v in sorted(tab,key=lambda q:-q[0])[:8]: print(stats([q[0] for q in v],str(k),[q[1] for q in v]),"dte"," ".join(f"{d_}:{np.mean([q[0] for q in v if q[2]==d_]):+.0f}" for d_ in range(5)))
