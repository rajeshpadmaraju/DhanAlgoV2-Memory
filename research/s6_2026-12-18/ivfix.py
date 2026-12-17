import numpy as np
exec(open("/private/tmp/claude-501/s/521206399689/scratchpad/s6/match.py").read().split("tot=[0,0]")[0])
import y26
def ratios(x):
    rs,_=rec(x); H={s.ts[11:16]:s for s in load(x)[0] if s.ts[17:19]=="00"}; A={"ce":[],"pe":[]}; Bb={"ce":[],"pe":[]}; px=[]
    for s in rs:
        if s.ts[17:19]>"05" or not "10:00"<=s.ts[11:16]<="14:00": continue
        h=H.get(s.ts[11:16]); t=ss.time_to_expiry_years(d.datetime.fromisoformat(s.ts),s.expiry)
        if not h: continue
        for k,p in s.points.items():
            if k not in h.points: continue
            for sd,c in(("ce",True),("pe",False)):
                if (k>s.spot)!=c: continue
                l,v,hv=getattr(p,sd+"_ltp"),getattr(p,sd+"_iv"),getattr(h.points[k],sd+"_iv")
                if not(25<=l<=70 and v and hv): continue
                A[sd].append(v/hv); Bb[sd].append(v/iv(s.spot,k,l,t,c))
    return A,Bb
DT={"2026-12-02","2026-12-03","2026-12-04","2026-12-09","2026-12-10","2026-12-11","2026-12-16"}
al={"ce":[],"pe":[]}; bl={"ce":[],"pe":[]}
for x in sorted(DT):
    a,b=ratios(x); print(x,"live IV / history IV",{k:round(float(np.median(v)),4) for k,v in a.items()},"live IV / own formula",{k:round(float(np.median(v)),4) for k,v in b.items()},len(a["ce"]))
    for k in al: al[k].append(np.median(a[k])); bl[k].append(np.median(b[k]))
KA={k:float(np.median(v)) for k,v in al.items()}; KB={k:float(np.median(v)) for k,v in bl.items()}; print("used",KA,KB)
_f=y26.fillin; _iv=y26.iv
def iv2(S_,K,p,t,call): return _iv(S_,K,p,t,call)*KB["ce" if call else "pe"]
def fill2(s):
    new={}
    for k,p in s.points.items(): new[k]=replace(p,ce_iv=p.ce_iv*KA["ce"],pe_iv=p.pe_iv*KA["pe"])
    s.points=new; return _f(s)
y26.iv=iv2; y26.fillin=fill2
if __name__=="__main__":
    print("\nDecember with corrected IV:")
    for x in sorted(DT):
        vx=V[x]; 
        if x=="2026-12-02": vx=[v for v in vx if v[0]>=rec(x)[0][0].epoch]
        o=y26.go((x,vx,[(.5,.015)]))[2][(.5,.015)]; print(x,[(r['e'],r['ce'],r['pe'],r['cr'],r['x'],r['xp'],round(r['net'])) for r in o[0]],"paper",RV[x])
    hist.HIST=B+"/data/server/history/nifty_1m"; hist.CACHE=B+"/data/server/history/cache"; hist.DAYS.remove("2026-12-16")
    C=[(tg,sl) for sl in(.015,.0025) for tg in(.5,.10,.15)]
    for y,f in(("2025","vix_2025.json"),("2026","vix_2026.json")):
        VV={}
        for t,c in json.load(open(HERE+"/"+f)): VV.setdefault(d.datetime.fromtimestamp(t,IST).date().isoformat(),[]).append((to_chart_epoch(t)+60,c))
        R=y26.pmap(y26.go,[(x,VV.get(x,[]),C) for x in hist.DAYS if x[:4]==y]); pickle.dump(R,open(HERE+f"/yfix{y[2:]}.pkl","wb"))
        for sl in(.0025,.015):
            for tg in(.5,.15,.1):
                T=[r for _,i,o in R if o for r in o[(tg,sl)][0]]; p=np.array([r['net'] for r in T]); w=np.array([abs(r['s1']-r['s0'])>=100 for r in T]); ev=[r['net'] for r in T if r['day'] in("2025-01-31","2025-02-01","2026-02-01")]; dc=sum(r['net'] for r in T if r['day'][5:7]=="12")
                print(y,"cost",sl,"target",tg,"n",len(p),f"won {np.mean(p>0):.0%}","net",round(p.sum()),"PF",round(p[p>0].sum()/-p[p<0].sum(),2),"t",round(p.mean()/p.std(ddof=1)*len(p)**.5,2),"worst",round(p.min()),"| <100pt",round(p[~w].sum()),(~w).sum(),">=100pt",round(p[w].sum()),w.sum(),"| budget days",round(sum(ev)),"| Dec",round(dc))
