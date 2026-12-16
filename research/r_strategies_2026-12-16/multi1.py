"""2025: positions held overnight or for days (same expiry), defined risk and not; plus daily direction rules."""
from sim import *
T=days(2025); D=[day(x) for x in T]
def hold(i,t,legs,j,t2,sl=None,tp=None):
    """open on day i at t+1, close on day j at t2 (open), checked on minute closes"""
    en=fill(D[i],legs,t+1,True)
    if en is None: return None
    g=np.array([l[2] for l in legs]); last=en.copy()
    for q in range(i,j+1):
        z=D[q]; ix=[z.ki(k) for k,_,_ in legs]; a=t+1 if q==i else 1; b=t2 if q==j else 374
        for m in range(a,b):
            c=np.array([z.C[m,x,l[1]] if x is not None else np.nan for x,l in zip(ix,legs)]); last=np.where(np.isnan(c),last,c); v=((last-en)*g).sum()
            if (sl and v<=-sl) or (tp and v>=tp): 
                ex=np.array([slip(p,-s) for p,s in zip(last,g)]); return settle(legs,en,ex)
    z=D[j]; far=[max(0,(z.s[t2]-k) if sd==0 else (k-z.s[t2])) for k,sd,_ in legs]; p=legs_px(z,legs,t2,z.C); p=np.where(np.isnan(p),np.where(g>0,np.maximum(far,.05),np.maximum(np.where(np.isnan(last),far,last),far)),p)   # out of the data window: a bought leg is worth no more than its intrinsic value
    return settle(legs,en,np.array([slip(v,-s) for v,s in zip(p,g)]))
def structs(a,s):
    return {"straddle":[(a,0,-1),(a,1,-1)],"strangle200":[(a+200,0,-1),(a-200,1,-1)],"fly300":[(a,0,-1),(a,1,-1),(a+300,0,1),(a-300,1,1)],"condor150/350":[(a+150,0,-1),(a-150,1,-1),(a+350,0,1),(a-350,1,1)],"condor250/450":[(a+250,0,-1),(a-250,1,-1),(a+450,0,1),(a-450,1,1)]}
if __name__=="__main__":
    print("== sold at 15:20, closed next day / at expiry")
    for lab,t2s in (("next day 09:20",("n",5)),("next day 10:15",("n",60)),("expiry day 15:15",("e",360))):
        for dt in (1,2,3,4):
            for n in structs(0,0):
                v=[];x=[]
                for i in range(len(D)-1):
                    if D[i].dte!=dt: continue
                    j=i+1 if t2s[0]=="n" else i+dt
                    if j>=len(D) or D[j].exp!=D[i].exp: continue
                    r=hold(i,365,structs(D[i].atm(365),0)[n],j,t2s[1])
                    if r is not None: v.append(r); x.append(T[i])
                print(stats(v,f"{lab:16s} dte{dt} {n}",x))
    print("== daily direction: correlation of past N-day move with next day's open->close / close->next close / 5 days")
    o=np.array([z.s[0] for z in D]); c=np.array([z.s[374] for z in D])
    for N in (1,2,3,5,10,14,20,30):
        i=np.arange(30,len(D)-5); p=c[i-1]-c[i-1-N]; 
        print(N,[f"{np.corrcoef(np.argsort(np.argsort(p)),np.argsort(np.argsort(y)))[0,1]*len(i)**.5:+.1f}" for y in (c[i]-o[i],c[i]-c[i-1],c[i+4]-c[i-1])],"points/day when fading, day session",round(np.mean(-np.sign(p)*(c[i]-o[i])),1),"H1",round(np.mean((-np.sign(p)*(c[i]-o[i]))[:108]),1),"H2",round(np.mean((-np.sign(p)*(c[i]-o[i]))[108:]),1))
