"""One row per minute (09:20-15:00) of five years: what was known at the close of minute t, and what buying at the open of t+1 then gave."""
from sc import *; import warnings; warnings.filterwarnings("ignore")
IX={x:i for i,x in enumerate(ALL)}
def prev(x): i=IX[x]; return [day(y) for y in ALL[max(0,i-10):i]]
def lagd(a,n): b=np.full_like(a,np.nan); b[n:]=a[n:]-a[:-n] if n else 0; return b
def roll(a,n,f): 
    o=np.full(len(a),np.nan); w=np.lib.stride_tricks.sliding_window_view(a,n); o[n-1:]=f(w,axis=1); return o
NAMES=[]
def one(x):
    if IX[x]<11: return None
    z=day(x); P=prev(x); s=z.s; n=375; R=np.arange(n); rng=np.mean([np.ptp(p.s) for p in P]); u=np.mean([np.mean(np.abs(np.diff(p.s))) for p in P])   # usual day range, usual 1-minute move
    at=np.round(s/50)*50; ki=np.array([z.ki(k) if z.ki(k) is not None else -1 for k in at]); ok=ki>=0; ki=np.where(ok,ki,0)
    g=lambda A,sd,off=0:np.where(ok,A[R,np.clip(ki+off,0,len(z.K)-1),sd],np.nan)
    F=at+g(z.C,0)-g(z.C,1); bad=np.isnan(F)|(np.abs(F-s)>250); F=np.where(bad,np.nan,F); i=np.where(~np.isnan(F))[0]
    if len(i)<300: return None
    F=F[np.maximum.accumulate(np.where(np.isnan(F),0,R))]; F=np.where(np.isnan(F),s,F)
    f={}
    for m in (1,2,3,5,10,15,30,60): f[f"move{m}"]=lagd(F,m)/u/m**.5
    bs=F-s; f["basis_chg1"]=lagd(bs,1)/u; f["basis_chg5"]=lagd(bs,5)/u; f["basis_vs30"]=(bs-roll(bs,30,np.mean))/u
    f["vwap_dist"]=(s-z.vwap)/rng; cm=np.cumsum(s)/(R+1); f["mean_dist"]=(s-cm)/rng
    hi,lo=np.maximum.accumulate(s),np.minimum.accumulate(s); f["day_place"]=(s-lo)/np.maximum(hi-lo,1)-.5; f["day_range"]=(hi-lo)/rng
    for m in (15,30,60): a,b=roll(s,m,np.max),roll(s,m,np.min); f[f"place{m}"]=(s-b)/np.maximum(a-b,1)-.5; f[f"range{m}"]=(a-b)/u/m**.5
    y=P[-1]; f["vs_prev_close"]=(s-y.s[374])/rng; f["vs_prev_high"]=(s-y.s.max())/rng; f["vs_prev_low"]=(s-y.s.min())/rng; f["gap"]=np.full(n,(s[0]-y.s[374])/rng)
    f["from_open"]=(s-s[0])/rng; f["trend5d"]=np.full(n,(y.s[374]-P[-6].s[374])/rng)
    v=z.vol; v30=roll(v,30,np.mean); f["vol_burst"]=np.log((v+1)/(v30+1)); f["vol3_burst"]=np.log((roll(v,3,np.mean)+1)/(v30+1))
    near=lambda A,sd:np.nansum([g(A,sd,o) for o in range(-3,4)],axis=0); vc,vp=near(z.V,0),near(z.V,1); f["cp_vol1"]=np.log((vc+1)/(vp+1)); f["cp_vol5"]=np.log((roll(vc,5,np.sum)+1)/(roll(vp,5,np.sum)+1)); f["cp_vol5_vs60"]=f["cp_vol5"]-np.log((roll(vc,60,np.sum)+1)/(roll(vp,60,np.sum)+1))
    f["signed_burst"]=f["vol_burst"]*np.sign(np.nan_to_num(f["move1"])); f["signed_burst3"]=f["vol3_burst"]*np.sign(np.nan_to_num(f["move3"]))
    clv=lambda sd:(g(z.C,sd)-g(z.L,sd))/np.maximum(g(z.H,sd)-g(z.L,sd),.05)-.5; f["close_in_bar"]=clv(0)-clv(1)
    OIc,OIp=near(z.OI,0),near(z.OI,1)
    for m in (3,15,45):
        d_=np.full((2,n),np.nan)
        for q in range(m,n):
            c=np.clip(np.arange(ki[q]-6,ki[q]+7),0,len(z.K)-1); now,old=z.OI[q][c],z.OI[q-m][c]; both=~np.isnan(now)&~np.isnan(old); T=np.nansum(np.where(both,old,0)); d_[:,q]=np.nansum(np.where(both,now-old,0),axis=0)/max(T,1)
        f[f"oi_flow{m}"]=(d_[1]-d_[0])*100; f[f"oi_add{m}"]=(d_[1]+d_[0])*100
    st=g(z.C,0)+g(z.C,1); same=lambda m:np.array([np.nan]*m+[z.C[q,ki[q],0]+z.C[q,ki[q],1]-z.C[q-m,ki[q],0]-z.C[q-m,ki[q],1] for q in range(m,n)])
    f["straddle_chg5"]=same(5)/st; f["straddle_chg15"]=same(15)/st; f["straddle_level"]=st/rng/np.sqrt(z.dte+.5)
    f["strike_frac"]=(s-at)/50; f["round100"]=(s-np.round(s/100)*100)/50; f["minute"]=R.astype(float); f["dte"]=np.full(n,float(z.dte))
    X=np.column_stack([f[k] for k in f]); Y=np.full((n,9),np.nan)        # synthetic future from the opens of t+1 to closes 1,3,5,10,15,30 minutes later; scalps on CE and PE
    Fo=np.full(n,np.nan)
    for t in range(4,345):
        i=ki[t]
        if not ok[t]: continue
        e=t+1; c0,p0=z.O[e,i,0],z.O[e,i,1]
        if np.isnan(c0) or np.isnan(p0): continue
        for j,m in enumerate((1,3,5,10,15,30)):
            q=min(t+m,374); Y[t,j]=(z.C[q,i,0]-z.C[q,i,1]-c0+p0)
        Y[t,6]=c0+p0
        for sd in (0,1):
            r=scalp(z.O[:,i,sd],z.H[:,i,sd],z.L[:,i,sd],z.C[:,i,sd],e,.05,.10,15); Y[t,7+sd]=r[0] if r else np.nan
    k=np.arange(4,345); return X[k].astype("f4"),Y[k].astype("f4"),k,x,list(f),u
if __name__=="__main__":
    R=[r for r in pmap(one,DAYS5) if r]; X=np.concatenate([r[0] for r in R]); Y=np.concatenate([r[1] for r in R]); t=np.concatenate([r[2] for r in R]); dy=np.concatenate([[int(r[3].replace("-",""))]*len(r[2]) for r in R]); u=np.concatenate([[r[5]]*len(r[2]) for r in R])
    np.savez(B+"/data/server/history/scalp_panel.npz",X=X,Y=Y,t=t,day=dy,u=u,names=np.array(R[0][4])); print(X.shape,Y.shape,len(R),"days; NaN share",np.isnan(X).mean().round(3)); print("typical size: 5-minute move std",np.nanstd(Y[:,2]).round(1),"points; 15-minute",np.nanstd(Y[:,4]).round(1),"| random scalps 5/10: CE",np.nanmean(Y[:,7]).round(0),"PE",np.nanmean(Y[:,8]).round(0))
