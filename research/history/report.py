import sys,pickle,statistics as st; sys.path.insert(0, __file__.rsplit("/",1)[0])
from hist import DAYS,EXP
R=pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/retest.pkl","rb"))
IDS=sorted({t["s"] for v in R.values() for t in v[0]},key=lambda s:(int("".join(c for c in s.split("_")[0] if c.isdigit())),s))
P=[("2025",lambda x:x<"2026"),("2026 to Nov",lambda x:"2026"<=x<"2026-12"),("Dec 2026",lambda x:x>="2026-12")]
print(f"{'':18s} trades  won  net/trade gross/trade   2025       2026-Nov   Dec26   t-stat  losing quarters  worst day  max drawdown")
for s in IDS:
    T=[(x,t) for x in DAYS for t in R[x][0] if t["s"]==s and x<"2026-12"]; n=len(T)
    if not n: continue
    v=[t["net"] for _,t in T]; day={x:sum(t["net"] for t in R[x][0] if t["s"]==s) for x in DAYS}; D=[day[x] for x in DAYS if x<"2026-12"]
    c=p=dd=0
    for z in D: c+=z; p=max(p,c); dd=min(dd,c-p)
    q={}
    for x in DAYS:
        if x<"2026-12": q.setdefault(x[:4]+str((int(x[5:7])-1)//3),0); q[x[:4]+str((int(x[5:7])-1)//3)]+=day[x]
    nz=[z for z in D if z]; tt=st.mean(nz)/st.stdev(nz)*len(nz)**.5 if len(nz)>2 else 0
    print(f"{s:18s} {n:5d}  {sum(a>0 for a in v)/n:4.0%} {sum(v)/n:+8.0f} {sum(t['gross'] for _,t in T)/n:+9.0f}  "+" ".join(f"{sum(day[x] for x in DAYS if f(x)):+10,.0f}" for _,f in P)+f"  {tt:+5.1f}   {sum(z<0 for z in q.values())}/{len(q)}   {min(D):+9,.0f} {dd:+11,.0f}")
def cut(name,s,key):
    g={}
    for x in DAYS:
        if x<"2026-12":
            for t in R[x][0]:
                if t["s"]==s: g.setdefault(key(x,t),[]).append(t["net"])
    print(name,"|"," ".join(f"{k}: n{len(v)} {sum(v)/len(v):+.0f}/trade;" for k,v in sorted(g.items())))
for s in ("S8_ADAPTIVE","S15_HYBRID","S17_STEADY_WALL","S10_CANDLE_BREAK"):
    cut(s+" playbook",s,lambda x,t:t["sig"].split("_")[1]); cut("   hour",s,lambda x,t:t["e"][11:13]); cut("   exit",s,lambda x,t:t["why"])
cut("S7 year","S7_EXPIRY_SCALP",lambda x,t:x[:4])
