"""Which measurements predict the next minutes? 2022-2024 only. Clustered by day: one number per day, t-value across days."""
import numpy as np, warnings; warnings.filterwarnings("ignore")
D=np.load("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/scalp_panel.npz"); X,Y,t,dy,u,N=D["X"],D["Y"],D["t"],D["day"],D["u"],list(D["names"])
yr=dy//10000; days=np.unique(dy[yr<=2024]); seg=[np.where(dy==x)[0] for x in days]; yy=np.array([x//10000 for x in days])
def score(x,y):
    """mean of sign-free daily covariance of the ranked feature (-1..1) with the future move in points"""
    o=[]
    for s in seg:
        a,b=x[s],y[s]; g=~np.isnan(a)&~np.isnan(b); o.append(np.nan if g.sum()<60 else np.mean(a[g]*b[g]))
    return np.array(o)
tr=yr<=2024; out=[]
for i,n in enumerate(N):
    x=X[:,i].astype(float); ref=np.sort(x[tr&~np.isnan(x)]); r=np.searchsorted(ref,x)/len(ref)*2-1; r[np.isnan(x)]=np.nan
    top=np.abs(r)>.8; row=[n]
    for h in (2,3,4):
        v=score(r,Y[:,h]); row.append(np.nanmean(v)/np.nanstd(v)*np.sum(~np.isnan(v))**.5)
        if h==2: row+= [np.nanmean(v[yy==q])/np.nanstd(v[yy==q])*np.sum(~np.isnan(v[yy==q]))**.5 for q in (2022,2023,2024)]
    ext=tr&top&~np.isnan(Y[:,2]); row.append(np.mean(np.sign(r[ext])*Y[ext,2])); ext=tr&top&~np.isnan(Y[:,4]); row.append(np.mean(np.sign(r[ext])*Y[ext,4])); out.append(row)
out.sort(key=lambda q:-abs(q[1]))
print("costs of one scalp are about 1.8 NIFTY points. Columns: t-value next 5 min (2022, 2023, 2024), next 10, next 15 | points gained in 5 / 15 min when the measurement is in its outer 20%")
for r in out: print(f"{r[0]:16s} 5m {r[1]:+5.1f} ({r[2]:+.1f} {r[3]:+.1f} {r[4]:+.1f}) 10m {r[5]:+5.1f} 15m {r[6]:+5.1f} | {r[7]:+.2f} / {r[8]:+.2f} points")
