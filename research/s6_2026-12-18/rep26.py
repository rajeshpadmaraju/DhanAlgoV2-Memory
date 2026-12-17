import pickle,numpy as np,collections
R=pickle.load(open("y26.pkl","rb"))
def st(p):
    p=np.array(p,float)
    if len(p)<2: return f"n {len(p)} {p}"
    e=np.cumsum(p); dd=(np.maximum.accumulate(np.r_[0,e])[1:]-e).max(); return f"n {len(p)} won {np.mean(p>0):.0%} tot {p.sum():+,.0f} avg {p.mean():+,.0f} PF {p[p>0].sum()/max(1,-p[p<0].sum()):.2f} t {p.mean()/p.std(ddof=1)*len(p)**.5:+.1f} dd {dd:,.0f} worst {p.min():,.0f} avgW {p[p>0].mean():,.0f} avgL {p[p<0].mean():,.0f}"
for sl in(.0025,.015):
  for tg in(.5,.1,.15):
    k=(tg,sl); T=[r for _,i,o in R if o for r in o[k][0]]; print(f"\n=== cost {sl} target {tg} | all:",st([r['net'] for r in T]),"still open",sum(o[k][1] for _,i,o in R if o))
    seen=set(); F=[r for r in T if not(r['day'] in seen or seen.add(r['day']))]; print("  first trade only:",st([r['net'] for r in F]))
    for nm,f in(("regime",lambda r:r['reg']),("exit",lambda r:r['why']),("month",lambda r:r['day'][5:7]),("dte",lambda r:r['dte']),("vix",lambda r:int(r['vix']))):
        g=collections.defaultdict(list); [g[f(r)].append(r['net']) for r in T]; print("  ",nm," | ".join(f"{a}: {len(v)} {sum(v):+,.0f}" for a,v in sorted(g.items(),key=lambda z:str(z[0]))))
    if sl==.0025:
        print("   worst5",[(r['day'],r['e'],r['x'],r['why'],round(r['s1']-r['s0']),round(r['net'])) for r in sorted(T,key=lambda r:r['net'])[:6]])
        if tg==.5:
            for a,b in((0,50),(50,100),(100,150),(150,250),(250,2000)):
                v=[r['net'] for r in T if a<=abs(r['s1']-r['s0'])<b]; print("   move",a,b,len(v),round(sum(v)),f"won {np.mean(np.array(v)>0):.0%}" if v else "")
            print("   open loss beyond 10k:",sum((r['worst'] or 0)<-10000 for r in T),"20k:",sum((r['worst'] or 0)<-20000 for r in T))
            rej=collections.Counter()
            for x,i,o in R:
                if not o: rej["nodata"]+=1
                elif not o[k][0]: q=o[k][2]; rej[max(q,key=q.get) if q else "none"]+=1
            print("   no-trade days, main reason",rej)
