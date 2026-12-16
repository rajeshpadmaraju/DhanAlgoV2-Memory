"""2025 only: which measurements say anything about NIFTY's next move? One value per day and clock time; t-values are across days."""
from bench import *; import warnings; warnings.filterwarnings("ignore")
T=days(2025); D=[day(x) for x in T]
cl=np.array([z.s[374] for z in D]); hi=np.array([z.s.max() for z in D]); lo=np.array([z.s.min() for z in D])
TT=[15,30,45,60,90,120,150,180,210,240,270,300,330]
def feats(i,t):
    z=D[i]; s=z.s; f={}; day_abs=np.mean(hi[i-14:i]-lo[i-14:i])
    prof=np.mean([abs(D[j].s[t]/D[j].s[0]-1) for j in range(i-14,i)])
    f["from open / usual move by now"]=(s[t]/s[0]-1)/prof
    f["distance from VWAP"]=(s[t]-z.vwap[t])/day_abs
    f["last 15 min"]=(s[t]-s[max(t-15,0)])/day_abs; f["last 30 min"]=(s[t]-s[max(t-30,0)])/day_abs; f["last 60 min"]=(s[t]-s[max(t-60,0)])/day_abs
    f["place in day range"]=(s[t]-s[:t+1].min())/max(np.ptp(s[:t+1]),1)-.5
    f["gap"]=(s[0]-cl[i-1])/day_abs; f["vs yesterday close"]=(s[t]-cl[i-1])/day_abs
    f["5-day trend"]=(cl[i-1]-cl[i-6])/day_abs; f["14-day trend"]=(cl[i-1]-cl[i-14])/day_abs
    b=(np.abs(z.K-s[t])<=300)
    def flow(a,u,v): return np.nansum(a[u:v+1][:,b],axis=(0,1))
    v=flow(z.V,max(t-30,0),t); f["put/call volume 30m"]=np.log((v[1]+1)/(v[0]+1)); v=flow(z.V,0,t); f["put/call volume day"]=np.log((v[1]+1)/(v[0]+1))
    def oi(q): 
        q=max(q,0); return np.nansum(np.nanmax(z.OI[max(q-5,0):q+1][:,b],axis=0),axis=0)
    a,c,e=oi(t),oi(t-30),oi(3); f["put-call OI added 30m"]=((a[1]-c[1])-(a[0]-c[0]))/(a.sum()+1); f["put-call OI added day"]=((a[1]-e[1])-(a[0]-e[0]))/(a.sum()+1); f["put/call OI level"]=np.log((a[1]+1)/(a[0]+1))
    k=z.atm(t); iv=lambda q,k,sd:(z.IV[max(q-3,0):q+1,z.ki(k),sd][~np.isnan(z.IV[max(q-3,0):q+1,z.ki(k),sd])][-1:] or [np.nan])[0] if z.ki(k) is not None else np.nan
    try: f["skew (put IV-call IV, 200 out)"]=iv(t,k-200,1)-iv(t,k+200,0)
    except Exception: f["skew (put IV-call IV, 200 out)"]=np.nan
    st=lambda q:z.px(z.C,q,k,0)+z.px(z.C,q,k,1)
    f["volume now vs day avg, signed by 15m move"]=np.sign(s[t]-s[max(t-15,0)])*np.mean(z.vol[max(t-14,0):t+1])/np.mean(z.vol[:t+1])
    f["big-volume direction"]=np.nansum(np.sign(np.diff(s[:t+1]))*np.diff(s[:t+1])**0*np.minimum(z.vol[1:t+1]/np.median(z.vol[:t+1]),5))/t
    return f
res={}
def one(i): return [(i,t,feats(i,t),D[i].s) for t in TT]
rows=[r for q in pmap(one,range(20,len(D))) for r in q]
names=list(rows[0][2])
print(f"{'feature':44s}"+"".join(f"{555+t:>0}"and f" {(555+t)//60:02d}:{(555+t)%60:02d}" for t in TT)+"   (t-value of the rank correlation with: move to close; then next 30 min)")
rk=lambda v:np.argsort(np.argsort(v)).astype(float)
for n in names:
    for lab,h in (("close",None),("30m",30)):
        o=[];allx=[];ally=[]
        for t in TT:
            X=np.array([r[2][n] for r in rows if r[1]==t]); Y=np.array([(r[3][374 if h is None else min(t+h,374)]-r[3][t]) for r in rows if r[1]==t]); g=~np.isnan(X)
            c=np.corrcoef(rk(X[g]),rk(Y[g]))[0,1] if g.sum()>30 else np.nan; o.append(c*g.sum()**.5); 
        print(f"{n:38s}{lab:>6s}"+"".join(f"{v:+6.1f}" for v in o)+f"   mean {np.nanmean(o):+.2f}")
