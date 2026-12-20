"""The same search for EVERY strategy of the 16 Dec retest (2025 + 2026): per strategy, every condition and every pair,
positive in both years (30+ trades each year); and how many such finds pure chance would give."""
import random, itertools, statistics as st, pickle
from collections import defaultdict
src=open(__file__.rsplit("/",1)[0]+"/run.py").read().split("R=pickle.load")[0]; exec(src)
R=pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/retest.pkl","rb"))
rows=[]
for d,(trades,_) in sorted(R.items()):
    by=defaultdict(list)
    for t in trades: by[t["s"]].append(t)
    for s,ts in by.items():
        prev=None
        for n,t in enumerate(sorted(ts,key=lambda t:t["e"]),1):
            f=features(t,n,prev); prev=t["net"]
            if f:
                f["signal"]=t["sig"]; rows.append({"s":s,"year":d[:4],"net":t["net"],"f":f})
def stat(xs):
    n=len(xs)
    if not n: return (0,0,0,0)
    v=[x["net"] for x in xs]; m=st.mean(v); sd=st.pstdev(v) if n>1 else 0
    return (n,m,sum(x>0 for x in v)/n,m/(sd/n**.5) if sd else 0)
fmt=lambda s:f"{s[0]:4d} {s[1]:+7,.0f} {s[2]:4.0%} t{s[3]:+5.1f}"
S=sorted({r["s"] for r in rows}); feats=[k for k in rows[0]["f"]]
print("== A. EVERY STRATEGY AS BUILT (trades, ₹ per trade, won, t) ==")
for s in S:
    a,b=stat([r for r in rows if r["s"]==s and r["year"]=="2025"]),stat([r for r in rows if r["s"]==s and r["year"]=="2026"])
    print(f"{s:20s} | 2025 {fmt(a)} | 2026 {fmt(b)}")
found=[]; ntests=0; chance=[0]*100; random.seed(2)
for s in S:
    Y={y:[r for r in rows if r["s"]==s and r["year"]==y] for y in ("2025","2026")}
    conds=[(k,v) for k in feats for v in sorted({r["f"][k] for r in Y["2025"]+Y["2026"]})]
    sel=[((k,v),) for k,v in conds]+[(a,b) for a,b in itertools.combinations(conds,2) if a[0]!=b[0]]
    idx={y:[[r for r in Y[y] if all(r["f"][k]==v for k,v in c)] for c in sel] for y in Y}
    shuf=[]
    for _ in range(100):
        nets=[r["net"] for r in Y["2026"]]; random.shuffle(nets); shuf.append({id(r):n for r,n in zip(Y["2026"],nets)})
    for ci,c in enumerate(sel):
        A,B=idx["2025"][ci],idx["2026"][ci]
        if min(len(A),len(B))<30: continue
        a,b=stat(A),stat(B); ntests+=1
        if a[1]>0:
            for j,sh in enumerate(shuf): chance[j]+= sum(sh[id(r)] for r in B)>0
            if b[1]>0: found.append((s,c,a,b))
print(f"\n== B. CONDITIONS AND PAIRS POSITIVE IN BOTH YEARS ==\ntested {ntests:,} (30+ trades in each year); positive in both years: {len(found)}; pure chance would give {st.mean(chance):.0f} (95% of tries: up to {sorted(chance)[94]})")
strong=[x for x in found if x[2][3]>=1.5 and x[3][3]>=1.5]
print(f"with real strength in both years (t at least 1.5 each): {len(strong)}")
print("\nThe 25 best by the weaker of the two years (t):")
for s,c,a,b in sorted(found,key=lambda x:-min(x[2][3],x[3][3]))[:25]:
    print(f"  {s:18s} {' AND '.join(k+' = '+v for k,v in c):70s} | 2025 {fmt(a)} | 2026 {fmt(b)}")
print("\nper strategy: finds positive in both years")
cnt=defaultdict(int)
for x in found: cnt[x[0]]+=1
print("  "+", ".join(f"{s} {cnt[s]}" for s in S))
print("\n== C. HIGHEST WIN RATES in both years (60%+ won each year, 30+ trades) and what they earned ==")
hw=[]
for s in S:
    Y={y:[r for r in rows if r["s"]==s and r["year"]==y] for y in ("2025","2026")}
    conds=[(k,v) for k in feats for v in sorted({r["f"][k] for r in Y["2025"]+Y["2026"]})]
    for c in [((k,v),) for k,v in conds]+[(a,b) for a,b in itertools.combinations(conds,2) if a[0]!=b[0]]:
        A=[r for r in Y["2025"] if all(r["f"][k]==v for k,v in c)]; B=[r for r in Y["2026"] if all(r["f"][k]==v for k,v in c)]
        if min(len(A),len(B))>=30:
            a,b=stat(A),stat(B)
            if a[2]>=.6 and b[2]>=.6: hw.append((s,c,a,b))
print(f"{len(hw)} found; of them positive in both years: {sum(1 for x in hw if x[2][1]>0 and x[3][1]>0)}")
for s,c,a,b in sorted(hw,key=lambda x:-min(x[2][2],x[3][2]))[:12]:
    print(f"  {s:18s} {' AND '.join(k+' = '+v for k,v in c):70s} | 2025 {fmt(a)} | 2026 {fmt(b)}")
