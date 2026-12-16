"""Outcome of every possible scalp: each minute, CE and PE at the money, several stop/target/time sets. Saved next to the panel (same rows)."""
from sc import *
SETS=[(.03,.06,10),(.05,.05,10),(.05,.10,15),(.05,.15,20),(.07,.14,20),(.10,.10,20),(.10,.20,30),(.10,9,30),(.20,9,30)]
def one(x):
    z=day(x); o=np.full((341,len(SETS),2,2),np.nan,"f4")
    for t in range(4,345):
        i=z.ki(z.atm(t))
        if i is None: continue
        for sd in (0,1):
            a=[v[:,i,sd] for v in (z.O,z.H,z.L,z.C)]
            for j,c in enumerate(SETS):
                r=scalp(*a,t+1,*c)
                if r: o[t-4,j,sd]=(r[0],r[1])
    return x,o
if __name__=="__main__":
    D=np.load(B+"/data/server/history/scalp_panel.npz"); dy=D["day"]; X=[str(q) for q in np.unique(dy)]; X=[f"{q[:4]}-{q[4:6]}-{q[6:]}" for q in X]
    R=pmap(one,X); O=np.concatenate([r[1] for r in R]); assert len(O)==len(dy); np.save(B+"/data/server/history/scalp_outcomes.npy",O); print(O.shape)
