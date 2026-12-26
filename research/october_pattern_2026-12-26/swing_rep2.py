import pickle,numpy as np,datetime as dt,itertools
S0="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/october_pattern_2026-12-26"; R=pickle.load(open(S0+"/swing.pkl","rb")); TWO=("2026-10-19","2026-10-26")
hm=lambda m:f"{(555+m)//60}:{(555+m)%60:02d}"
x=pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/retest.pkl","rb"))
E=[(d,t["net"]) for d in x if d<"2026-12" for t in x[d][0] if t["s"]=="S11_TWO_HOUR_TREND"]; dd={r[0] for r in R}
M=[(r[0],o[8]) for r in R if r[0]>="2025" for o in r[9] if o[1]=="11:15 once" and o[2]=="S11 exit"]
de={}; dm={}
for d,n in E: de[d]=de.get(d,0)+n
for d,n in M: dm[d]=dm.get(d,0)+n
ks=sorted((set(de)|set(dm))&dd); print("CHECK vs engine S11 2025-Nov 2026: engine",len(E),round(sum(n for _,n in E)),"| mine",len(M),round(sum(n for _,n in M)),"| daily correlation",round(np.corrcoef([de.get(k,0) for k in ks],[dm.get(k,0) for k in ks])[0,1],2))
for r in R:
    if r[0] in TWO:
        print(r[0],"dte",r[8])
        for o in r[9]: print("    ",o[1],"|",o[2],"|",hm(o[3]),"CE" if o[4]>0 else "PE",o[5],"->",o[6],hm(o[7]),round(o[8]))
wide={}
for i,r in enumerate(R): wide[r[0]]=i>=20 and r[4]>=1.2*np.mean([q[4] for q in R[i-20:i]])
F={"pattern only":lambda r:True,"+ wide morning":lambda r:wide[r[0]],"+ expiry day or day before":lambda r:r[8]<=1,"+ expiry day":lambda r:r[8]==0,"+ Monday":lambda r:dt.date.fromisoformat(r[0]).weekday()==0,"+ wide + near expiry":lambda r:wide[r[0]] and r[8]<=1}
T=[r for r in R if r[0] not in TWO]
def line(f,sel,mode,ex,yrs=None,th=1.5):
    v=[];n=w=0
    for r in T:
        if yrs and r[0][:4] not in yrs: continue
        z=0
        if f(r):
            for o in r[9]:
                if o[1]==mode and o[2]==ex:
                    k="none" if abs(r[1])<th else "against" if r[1]*o[4]<0 else "with"
                    if sel=="all" or k==sel: z+=o[8]; n+=1; w+=o[8]>0
        v.append(z)
    v=np.array(v,float); return n,w/max(n,1),v.sum(),(v.mean()/v.std(ddof=1)*len(v)**.5 if v.std()>0 else 0),np.sort(v)[:-5].sum(),int((v!=0).sum())
Y=("2022","2023","2024","2025","2026"); allr=[]
for mode in("11:15 once","any time"):
    for ex in("S11 exit","let it run","to 15:10"):
        print(f"\n[{mode} | {ex}]")
        for nm,f in F.items():
            a=line(f,"against",mode,ex); ys=[round(line(f,"against",mode,ex,(y,))[2]/1e3) for y in Y]; allr.append((a[3],mode,ex,nm)); print(f"  {nm:28} days {a[5]:3} n {a[0]:4} won {a[1]:.0%} net {a[2]/1e3:+6.0f}k t {a[3]:+.2f} w/o best5 {a[4]/1e3:+5.0f}k years {ys}")
        a=line(F["pattern only"],"all",mode,ex); print(f"  {'(every day, no swing rule)':28} days {a[5]:3} n {a[0]:4} won {a[1]:.0%} net {a[2]/1e3:+6.0f}k t {a[3]:+.2f} w/o best5 {a[4]/1e3:+5.0f}k years {[round(line(F['pattern only'],'all',mode,ex,(y,))[2]/1e3) for y in Y]}")
        a=line(F["+ expiry day or day before"],"all",mode,ex); print(f"  {'(near expiry, no swing rule)':28} days {a[5]:3} n {a[0]:4} won {a[1]:.0%} net {a[2]/1e3:+6.0f}k t {a[3]:+.2f} w/o best5 {a[4]/1e3:+5.0f}k years {[round(line(F['+ expiry day or day before'],'all',mode,ex,(y,))[2]/1e3) for y in Y]}")
allr.sort(reverse=True); print("\ncombinations",len(allr),"positive",sum(q[0]>0 for q in allr),"best t",allr[:3])
print("matching days in 2026:",[(r[0],round(r[1],1)) for r in T if r[0]>="2026" and r[2] and abs(r[1])>=1.5 and r[1]*r[2]<0])
