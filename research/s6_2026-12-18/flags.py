import sys,os; HERE="/private/tmp/claude-501/s/521206399689/scratchpad/s6"; sys.path.insert(0,HERE)
from y26 import *; import numpy as np
VX={}
for f in("vix_2025.json","vix_2026.json"):
    for t,c in json.load(open(HERE+"/"+f)): VX.setdefault(d.datetime.fromtimestamp(t,IST).date().isoformat(),[]).append((d.datetime.fromtimestamp(t,IST).strftime("%H:%M"),c))
T=[r for f in("yfix25.pkl","yfix26.pkl") for _,i,o in pickle.load(open(HERE+"/"+f,"rb")) if o for r in o[(.5,.0025)][0]]
def feat(r):
    x=r['day']; i=DAYS.index(x); S=load(x)[0]; P=load(DAYS[i-1])[0]; pc=P[-1].spot; a=[s.spot for s in S if s.ts[11:16]<=r['e']]; ps=[s.spot for s in P]; n=r['s0']
    h=[]
    for k in range(1,6):
        if i-k>=0: q=[s.spot for s in load(DAYS[i-k])[0]]; h.append((max(q)-min(q))/q[0]*100)
    vp=VX[DAYS[i-1]][-1][1] if DAYS[i-1] in VX else np.nan; vn=r['vix']; l15=[s.spot for s in S if s.ts[11:16]<=r['e']][-30:]
    return dict(gap=abs(a[0]/pc-1)*100,move=abs(n/a[0]-1)*100,frompc=abs(n/pc-1)*100,rng=(max(a)-min(a))/n*100,prevrng=(max(ps)-min(ps))/pc*100,avg5=np.mean(h),vix=vn,vixchg=(vn/vp-1)*100,last15=(max(l15)-min(l15))/n*100,dte=r['dte'],cr=r['cr'],dist=min(r['ce']-n,n-r['pe'])/n*100)
F=[feat(r) for r in T]; p=np.array([r['net'] for r in T]); Y=np.array([r['day'][:4] for r in T]); big=p<-20000
print("n",len(p),"big",big.sum(),"net",round(p.sum()))
print("\nBIG LOSSES")
for r,f in sorted(zip(T,F),key=lambda z:z[0]['net'])[:14]: print(r['day'],d.date.fromisoformat(r['day']).strftime("%a"),r['e'],r['x'],r['why'],round(r['net']),"move",round(r['s1']-r['s0']),{k:round(float(v),2) for k,v in f.items()})
print("\nflag: value split at median/top quarter; AUC for a >20k loss; net of top quarter vs rest by year")
for k in F[0]:
    v=np.array([f[k] for f in F],float); ok=~np.isnan(v); a=v[ok&big]; b=v[ok&~big]; auc=np.mean([(x>y)+.5*(x==y) for x in a for y in b]); q=np.nanpercentile(v,75); t=v>=q; ql=np.nanpercentile(v,25); lo=v<=ql
    print(f"{k:8s} AUC {auc:.2f} | top quarter >= {q:.2f}: n {t.sum()} net {p[t].sum():+,.0f} big {big[t].sum()} (25: {p[t&(Y=='2025')].sum():+,.0f}, 26: {p[t&(Y=='2026')].sum():+,.0f}) | bottom <= {ql:.2f}: n {lo.sum()} net {p[lo].sum():+,.0f} big {big[lo].sum()} (25: {p[lo&(Y=='2025')].sum():+,.0f}, 26: {p[lo&(Y=='2026')].sum():+,.0f})")
pickle.dump((T,F),open(HERE+"/flags.pkl","wb"))
wd=[d.date.fromisoformat(r['day']).strftime("%a") for r in T]
for w in sorted(set(wd)): m=np.array([a==w for a in wd]); print(w,m.sum(),round(p[m].sum()),"big",big[m].sum(),"25",round(p[m&(Y=='2025')].sum()),"26",round(p[m&(Y=='2026')].sum()))
print("days traded",sorted({r['day'] for r in T}))
