import pickle,numpy as np
J,DT,T=pickle.load(open("near.pkl","rb")); TWO=("2026-10-19","2026-10-26")
b=[t for t in T if t[0]=="base" and t[2]<=1 and t[1]<"2026-12"]; r=[t for t in b if t[1] not in TWO]; n=np.array([t[8] for t in r]); d={}
for t in r: d[t[1]]=d.get(t[1],0)+t[8]
v=np.array([d[k] for k in sorted(d)]); eq=np.cumsum(v); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
print("trades",len(n),"days",len(v),"won",round((n>0).mean(),3),"avg win",round(n[n>0].mean()),"avg loss",round(n[n<=0].mean()),"worst trade",round(n.min()),"worst day",round(v.min()),"max drawdown",round(dd),"median trade",round(np.median(n)),"mean premium",round(np.mean([t[5] for t in r])))
s=m=0
for q in n: s=s+1 if q<=0 else 0; m=max(m,s)
print("longest losing run",m,"trades; days/yr",len(v)/4.9); print("two Oct days",[(t[1],t[5],t[6],round(t[8])) for t in b if t[1] in TWO])
mo={}
for k in sorted(d): mo[k[:7]]=mo.get(k[:7],0)+d[k]
print("2026 months",{k[5:]:round(q/1e3) for k,q in mo.items() if k>="2026"},"months up",sum(q>0 for q in mo.values()),"of",len(mo))
D=[t for t in T if t[0]=="base" and t[2]<=1 and "2026-12"<=t[1]<"2026-12-23"]; print("Dec unseen",[(t[1],round(t[8])) for t in D],round(sum(t[8] for t in D)))
print("Dec days near expiry in data",[d for d in J if "2026-12"<=d<"2026-12-23" and DT[d]<=1])
