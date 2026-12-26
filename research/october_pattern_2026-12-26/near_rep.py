import pickle,numpy as np
J,DT,T=pickle.load(open("near.pkl","rb")); TWO=("2026-10-19","2026-10-26"); V=list(dict.fromkeys(t[0] for t in T))
def L(nm,days,dt=(0,1)):
    s={d:0. for d in days if d not in TWO}; n=w=0
    for t in T:
        if t[0]==nm and t[2] in dt and t[1] in s: s[t[1]]+=t[8]; n+=1; w+=t[8]>0
    v=np.array(list(s.values())); sd=v.std(ddof=1); return n,w/max(n,1),v.sum(),v.mean()/sd*len(v)**.5 if sd else 0,np.sort(v)[:-5].sum(),np.sort(v)[:-10].sum()
H=[d for d in J if d<"2026-12"]; Y=("2022","2023","2024","2025","2026")
print("near expiry (expiry day + day before), hold to 15:10; Jan 2022-Nov 2026 without the two October days")
for nm in V:
    a=L(nm,H); print(f"{nm:40} n {a[0]:4} won {a[1]:.0%} net {a[2]/1e5:+6.2f}L avg {a[2]/max(a[0],1):+6.0f} t {a[3]:+.2f} -best5 {a[4]/1e5:+5.1f} -best10 {a[5]/1e5:+5.1f} | {[round(L(nm,[d for d in H if d[:4]==y])[2]/1e3) for y in Y]}")
print("\nbase by days to expiry"); 
for k in range(5): a=L("base",H,(k,)); print(k,f"n {a[0]} won {a[1]:.0%} net {a[2]/1e5:+.2f}L t {a[3]:+.2f} -best5 {a[4]/1e5:+.1f}",[round(L("base",[d for d in H if d[:4]==y],(k,))[2]/1e3) for y in Y])
b=[t for t in T if t[0]=="base" and t[2]<=1 and t[1] not in TWO and t[1]<"2026-12"]
print("\nbest 8",[(t[1],t[2],t[5],t[6],round(t[8]/1e3)) for t in sorted(b,key=lambda t:-t[8])[:8]])
print("since Tuesday expiry (Sep 2025-Nov 2026):",[round(q,2) for q in L("base",[d for d in H if d>="2025-09"])])
print("\nDECEMBER 2026 (never used above)"); 
for t in T:
    if t[0]=="base" and t[2]<=1 and t[1]>="2026-12": print("  ",t[1],"dte",t[2],f"{(555+t[3])//60}:{(555+t[3])%60:02d}","CE" if t[4]>0 else "PE",t[5],"->",t[6],f"{(555+t[7])//60}:{(555+t[7])%60:02d}",round(t[8]))
# matched trades vs the engine
x=pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/retest.pkl","rb")); R=pickle.load(open("swing.pkl","rb"))
E={(d,(int(t["e"][11:13])*60+int(t["e"][14:16])-555)//3,t["ot"]):t for d in x for t in x[d][0] if t["s"]=="S11_TWO_HOUR_TREND"}
m=[(E[k],o) for r in R for o in r[9] if o[1]=="11:15 once" and o[2]=="S11 exit" for k in[(r[0],o[3]//3,"CE" if o[4]>0 else "PE")] if k in E]
print("\nmatched with engine:",len(m),"entry price engine/mine",round(np.mean([a["ep"]/o[5]-1 for a,o in m])*100,2),"% ; exit",round(np.mean([a["xp"]/o[6]-1 for a,o in m])*100,2),"% ; avg net engine",round(np.mean([a["net"] for a,_ in m])),"mine",round(np.mean([o[8] for _,o in m])))
for w in("sl_premium","trailing_stop_exit","hold_time_exceeded"):
    q=[(a["net"],o[8],a["xp"]/a["ep"]-1,o[6]/o[5]-1) for a,o in m if a["why"]==w]; print("  ",w,len(q),"engine",round(np.mean([z[0] for z in q])),"mine",round(np.mean([z[1] for z in q])),"exit/entry",round(np.mean([z[2] for z in q]),3),round(np.mean([z[3] for z in q]),3))
