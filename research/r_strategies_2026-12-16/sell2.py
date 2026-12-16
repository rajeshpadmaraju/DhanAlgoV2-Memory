"""2025: which conditions make a sold strangle/straddle better? Each condition split into thirds, shown for H1 and H2 of 2025."""
from sim import *; import warnings; warnings.filterwarnings("ignore")
T=days(2025); D=[day(x) for x in T]; RNG=np.array([np.ptp(z.s) for z in D]); CL=np.array([z.s[374] for z in D]); G=np.array([0]+[D[i].s[0]-CL[i-1] for i in range(1,len(D))])
def straddle_series(z,t,k):
    i=z.ki(k); return z.C[:t+1,i,0]+z.C[:t+1,i,1]
def feats(i,t):
    z=D[i]; s=z.s; a=z.atm(t); ar=RNG[i-14:i].mean(); st=z.px(z.C,t,a,0)+z.px(z.C,t,a,1); f={}
    f["premium / usual day range"]=st/ar/np.sqrt(z.dte+.5); f["range so far / usual"]=np.ptp(s[:t+1])/ar; f["yesterday range / usual"]=RNG[i-1]/ar
    f["abs gap / usual range"]=abs(G[i])/ar; f["abs VWAP distance"]=abs(s[t]-z.vwap[t])/ar; f["last 30 min range"]=np.ptp(s[max(t-30,0):t+1])/ar
    f["3-day range trend"]=RNG[i-3:i].mean()/ar
    v=straddle_series(z,t,a); vol=z.V[:t+1,z.ki(a)].sum(1); g=~np.isnan(v)&~np.isnan(vol); f["straddle vs its VWAP"]=st/((v[g]*vol[g]).sum()/max(vol[g].sum(),1))-1
    f["straddle change 30m"]=st/(v[max(t-30,0)] if not np.isnan(v[max(t-30,0)]) else np.nan)-1
    f["volume now / day"]=np.mean(z.vol[max(t-15,0):t+1])/np.mean(z.vol[:t+1]); b=np.abs(z.K-s[t])<=300
    oi=lambda q:np.nansum(np.nanmax(z.OI[max(q-5,0):q+1][:,b],axis=0)); f["OI growth day"]=oi(t)/oi(3)-1
    iv=z.IV[max(t-5,0):t+1,z.ki(a)]; f["ATM IV"]=np.nanmean(np.where(iv>0,iv,np.nan)); f["days to expiry"]=z.dte; f["2-week trend size"]=abs(CL[i-1]-CL[i-14])/ar
    return f
def one(i):
    z=D[i]; o={}
    for t in (15,60,120,180):
        a=z.atm(t); st=z.px(z.C,t,a,0)+z.px(z.C,t,a,1)
        try: f=feats(i,t)
        except Exception: continue
        for n,l in (("strangle",[(a+150,0,-1),(a-150,1,-1)]),("straddle",[(a,0,-1),(a,1,-1)])):
            r=trade(z,l,t,sl=.2*st)
            if r: o[(n,t)]=(r[0],f,i)
    return o
if __name__=="__main__":
    R=pmap(one,range(14,len(D)))
    for n in("strangle","straddle"):
        print("==",n,"sold with a 20% stop; avg per trade by thirds low/mid/high [first half | second half of 2025]; corr t pooled over 4 entry times")
        for fn in feats(30,120):
            out=[];ts=[]
            for t in (15,60,120,180):
                v=[r[(n,t)] for r in R if (n,t) in r]; X=np.array([q[1][fn] for q in v]); P=np.array([q[0] for q in v]); I=np.array([q[2] for q in v]); g=~np.isnan(X); X,P,I=X[g],P[g],I[g]
                rk=np.argsort(np.argsort(X))/len(X); h=I<130; f=lambda m:f"{P[m].mean()/1000:+5.1f}"
                ts.append(np.corrcoef(rk,np.argsort(np.argsort(P)))[0,1]*len(X)**.5)
                out.append(f"{(555+t)//60}:{(555+t)%60:02d} "+" ".join(f(h&(rk>=a)&(rk<a+1/3)) for a in(0,1/3,2/3))+"|"+" ".join(f(~h&(rk>=a)&(rk<a+1/3)) for a in(0,1/3,2/3)))
            print(f"{fn:26s} t {np.mean(ts):+.1f}  "+"   ".join(out))
