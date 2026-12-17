import pickle,numpy as np
for y in("y25","y26"):
    R=pickle.load(open(y+".pkl","rb"))
    for sl in(.0025,.015):
        for tg in(.5,.15,.1):
            T=[(r['day'],r['net']) for _,i,o in R if o for r in o[(tg,sl)][0]]; dd={}
            for a,b in T: dd[a]=dd.get(a,0)+b
            v=sorted(dd.values()); t=sum(v); j=sum(b for a,b in T if a[5:7]!="12"); print(y,sl,tg,"n",len(T),"tot",round(t),"Jan-Nov",round(j),"n",sum(a[5:7]!="12" for a,_ in T),"w/o best 2 days",round(t-sum(v[-2:])),"best days",sorted(dd.items(),key=lambda z:-z[1])[:3])
    T=[r for _,i,o in R if o for r in o[(.5,.0025)][0]]; z=[r['net'] for r in T if abs(r['s1']-r['s0'])<100]; w=[r['net'] for r in T if abs(r['s1']-r['s0'])>=100]; print(y,"move<100",len(z),round(sum(z)),">=100",len(w),round(sum(w)))
