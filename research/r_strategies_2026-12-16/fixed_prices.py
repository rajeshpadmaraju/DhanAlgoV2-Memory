"""
R1-R6 with options outside the data window priced by extension (see wing_check.py) in every place: marks, stops, exits. Rules unchanged.
Replaces the results in results_2025/2026/2022_2024/real_costs: sim.trade kept the LAST price of a leg that left the window (too high for the bought
wing), multi1.hold priced it at 0.05 (too low). Both costs: 0.5% as before and 0.2% as measured on our recordings.
"""
from wing_check import *; import frozen, multi1
def priced(z,legs,q,arr,last):
    g=[]
    for i,(k,sd,s) in enumerate(legs):
        j=z.ki(k); v=arr[q,j,sd] if j is not None else np.nan
        if np.isnan(v) and j is not None and arr is not z.C: v=z.C[q,j,sd]
        if np.isnan(v): v=model(z,q,k,sd)
        g.append(last[i] if np.isnan(v) else v)
    return np.array(g)
def trade2(z,legs,t,t_out=360,sl=None,tp=None,stop_fn=None):
    en=fill(z,legs,t+1,True)
    if en is None: return None
    g=np.array([l[2] for l in legs]); last=en.copy(); why="time"; q=t+1
    for q in range(t+1,t_out+1):
        last=priced(z,legs,q,z.C,last); v=((last-en)*g).sum()
        if sl is not None and v<=-sl: why="stop"; break
        if tp is not None and v>=tp: why="target"; break
        if stop_fn is not None and stop_fn(z,q): why="signal"; break
    p=priced(z,legs,min(q+1,374),z.O,last); return settle(legs,en,np.array([slip(v,-s) for v,s in zip(p,g)])),q+1,why
def hold2(i,t,legs,j,t2,sl=None,tp=None):
    D=multi1.D; en=fill(D[i],legs,t+1,True)
    if en is None: return None
    g=np.array([l[2] for l in legs]); last=priced(D[i],legs,374,D[i].C,en.copy())
    for q in range(i+1,j+1): last=priced(D[q],legs,t2 if q==j else 374,D[q].C,last)
    return settle(legs,en,np.array([slip(v,-s) for v,s in zip(last,g)]))
frozen.trade=trade2; frozen.hold=hold2
def work2(x):
    ar=ar_(IX[x]) if IX[x]>=16 else None; return {r:run1(x,r,BASE[r],ar) for r in BASE}
if __name__=="__main__":
    T=[x for y in range(2022,2027) for x in days(y)]; import pickle; keep={}
    for c in (.005,.002):
        bench.SLIP=c; R=pmap(work2,T); keep[c]=R; print(f"=== cost {c:.1%} per fill, 10 lots")
        for r in BASE:
            v=[(q[r],x) for q,x in zip(R,T) if q[r] is not None]; print(stats([a for a,x in v if x[:4]!="2025"],f"  {r}: 2022-24 + 2026")+" | "+" ".join(f"{y} {sum(a for a,x in v if x[:4]==y)/1000:+.0f}k" for y in("2022","2023","2024","2025","2026")))
    pickle.dump((T,keep),open(f"{B}/data/server/history/r_fixed.pkl","wb"))
