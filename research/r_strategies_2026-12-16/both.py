from frozen import *; import pickle
P={y:pickle.load(open(f"{B}/data/server/history/r_{y}.pkl","rb")) for y in (2025,2026)}
for r in BASE:
    v=[(q[(r,"base")],x) for y in P for x,q in zip(*P[y]) if q[(r,"base")] is not None]; print(stats([a for a,_ in v],r+" both",[b for _,b in v]))
    m={}
    for a,b in v: m[b[:7]]=m.get(b[:7],0)+a
    print("    months positive",sum(q>0 for q in m.values()),"/",len(m),"worst month",min(m,key=m.get),round(min(m.values())/1000),"k | worst 3 trades",[(b,round(a/1000)) for a,b in sorted(v)[:3]])
