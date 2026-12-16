"""Readable scalping rules on 2022, 2023, 2024 (found here); one position at a time, next trade at least 5 minutes after the last exit. Net rupees per trade at 10 lots, all costs in."""
import numpy as np, warnings, sys; warnings.filterwarnings("ignore")
H="/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/"; D=np.load(H+"scalp_panel.npz"); X,Y,t,dy,N=D["X"],D["Y"],D["t"],D["day"],list(D["names"]); O=np.load(H+"scalp_outcomes.npy"); yr=dy//10000
SETS=["3/6 10m","5/5 10m","5/10 15m","5/15 20m","7/14 20m","10/10 20m","10/20 30m","10/- 30m","20/- 30m"]; F={n:X[:,i] for i,n in enumerate(N)}
def trades(side,j,years):
    """side: +1 CE, -1 PE, 0 none, per row"""
    out=[]; free=-1; last=0
    for r in np.where((side!=0)&np.isin(yr,years))[0]:
        if dy[r]!=last: last=dy[r]; free=-1
        if t[r]<free: continue
        p,m=O[r,j,0 if side[r]>0 else 1]
        if np.isnan(p): continue
        out.append((dy[r],p)); free=t[r]+m+5
    return out
def both(up,dn): return np.where(up,1,np.where(dn,-1,0))
def sym(f): return both(f(1),f(-1))
q=lambda n,g,lo: np.nan_to_num(F[n]*g,nan=-9e9)>lo
tm=lambda a,b:(t>=a)&(t<b)
RULES={
 "random-like: every 10 min CE/PE alternating":np.where(t%10==0,np.where((t//10)%2==0,1,-1),0),
 "fresh OI 3m strong":sym(lambda g:q("oi_flow3",g,.6)),
 "fresh OI 3m + 15m":sym(lambda g:q("oi_flow3",g,.4)&q("oi_flow15",g,1.)),
 "trend (VWAP, open) ":sym(lambda g:q("vwap_dist",g,.15)&q("from_open",g,.15)),
 "trend + OI 15m":sym(lambda g:q("vwap_dist",g,.15)&q("from_open",g,.15)&q("oi_flow15",g,1.)),
 "trend + OI 3m":sym(lambda g:q("vwap_dist",g,.15)&q("from_open",g,.15)&q("oi_flow3",g,.4)),
 "trend + OI + pullback":sym(lambda g:q("vwap_dist",g,.15)&q("from_open",g,.15)&q("oi_flow15",g,1.)&q("move5",-g,.7)),
 "trend + pullback":sym(lambda g:q("vwap_dist",g,.15)&q("from_open",g,.15)&q("move5",-g,1.)),
 "trend + OI + new 30m extreme":sym(lambda g:q("vwap_dist",g,.15)&q("oi_flow15",g,1.)&q("place30",g,.45)),
 "burst: fast move + volume":sym(lambda g:q("move2",g,2.5)&(np.nan_to_num(F["vol_burst"])>.7)),
 "fade the burst":sym(lambda g:q("move2",-g,2.5)&(np.nan_to_num(F["vol_burst"])>.7)),
 "squeeze break (30m range small)":sym(lambda g:(np.nan_to_num(F["range30"],nan=9)<2.2)&q("place30",g,.45)&q("move2",g,1.)),
 "fade 15m extreme, flat day":sym(lambda g:q("place15",-g,.45)&(np.abs(np.nan_to_num(F["vwap_dist"]))<.1)),
 "first 30 min with the open move":sym(lambda g:tm(5,35)&q("from_open",g,.2)&q("move2",g,.5)),
 "opening fade":sym(lambda g:tm(5,35)&q("from_open",-g,.25)&q("move2",g,.3)),
 "put/call volume extreme + OI":sym(lambda g:q("cp_vol5",-g,.5)&q("oi_flow3",g,.3)),
}
def show(years,names=None,sets=range(9)):
    for n,s in RULES.items():
        if names and n not in names: continue
        row=[]
        for j in sets:
            T=trades(s,j,years); p=np.array([a for _,a in T]); 
            if len(p)<30: row.append("   -  "); continue
            by=[np.mean([a for x,a in T if x//10000==y] or [0]) for y in years]; row.append(f"{p.mean():+5.0f}({p.mean()/p.std()*len(p)**.5:+.1f}{'*' if min(by)>0 else ''})")
        print(f"{n:42s} n {len(p):5d} | "+" ".join(row))
if __name__=="__main__": print(" "*52+"   ".join(SETS)); show((2022,2023,2024)); print("* = positive in every year")
