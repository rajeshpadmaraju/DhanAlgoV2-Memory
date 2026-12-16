"""All measurements together: learn on 2022-2023, look at 2024. Does the forecast beat the cost of a scalp (about 1.8 NIFTY points)? 2025-2026 stays closed here."""
import numpy as np, warnings; warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor as G
from sklearn.linear_model import Ridge
D=np.load("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/scalp_panel.npz"); X,Y,t,dy,N=D["X"],D["Y"],D["t"],D["day"],list(D["names"]); yr=dy//10000
a=(yr<=2023); b=yr==2024; med=np.nanmedian(X[a],0); sd=np.nanstd(X[a],0); Z=np.clip(np.nan_to_num((X-med)/sd),-4,4)
def rep(p,h,lab,m,y15):
    g=m&~np.isnan(Y[:,h]); q=p[g]; y=Y[g,h]; c=np.corrcoef(q,y)[0,1]; o=[]
    for s in (.2,.05,.01):
        k=np.abs(q)>=np.quantile(np.abs(q),1-s); o.append(f"top {s:.0%}: {np.mean(np.sign(q[k])*y[k]):+.2f} pts")
    k=np.abs(q)>=np.quantile(np.abs(q),.95); dd=dy[g][k]; sg=np.sign(q[k]); P=np.where(sg>0,Y[g][k][:,7],Y[g][k][:,8]); P=P[~np.isnan(P)]
    print(f"  {lab:28s} corr {c:+.3f} | "+" ".join(o)+f" | scalp 5%/10% on the top 5%: {P.mean():+,.0f} per trade (n {len(P)})")
for h,hn in ((2,"5 min"),(3,"10 min"),(4,"15 min"),(5,"30 min")):
    g=a&~np.isnan(Y[:,h]); cut=np.percentile(np.abs(Y[g,h]),99); y=np.clip(Y[g,h],-cut,cut); print(hn)
    r=Ridge(alpha=len(y)*.02).fit(Z[g],y); rep(r.predict(Z),h,"linear, 2022-23 (learned on)",a,0); rep(r.predict(Z),h,"linear, 2024 (new)",b,0)
    m=G(max_iter=150,learning_rate=.03,max_leaf_nodes=15,min_samples_leaf=2000,l2_regularization=50,random_state=0).fit(X[g],y); p=m.predict(X); rep(p,h,"trees, 2022-23 (learned on)",a,0); rep(p,h,"trees, 2024 (new)",b,0)
    if h==4: w=np.argsort(-abs(r.coef_))[:10]; print("   biggest linear weights:",[(N[i],round(float(r.coef_[i]),2)) for i in w])
