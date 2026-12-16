"""Multi-leg trade simulator. Decide on the close of minute t, fill at the open of t+1, every leg with slippage and charges."""
from bench import *
def legs_px(z,legs,t,arr): return np.array([z.px(arr,t,k,sd) for k,sd,_ in legs])
def fill(z,legs,t,opening):
    """per-unit fill prices at the open of minute t (None when a leg has no price)"""
    p=legs_px(z,legs,t,z.O)
    if np.isnan(p).any(): return None
    return np.array([slip(v,(g if opening else -g)) for v,(_,_,g) in zip(p,legs)])
def settle(legs,en,ex,q=QTY):
    g=np.array([l[2] for l in legs]); pnl=((ex-en)*g).sum()*q
    buy=(np.where(g>0,en,ex)).sum()*q; sell=(np.where(g>0,ex,en)).sum()*q
    return pnl-charges(buy,sell,2*len(legs))
def trade(z,legs,t,t_out=360,sl=None,tp=None,stop_fn=None):
    """legs [(strike, side, +1 buy / -1 sell)]. sl/tp in points of the whole position, judged on minute closes; stop_fn(z,t) -> exit. Returns (net, t_exit, reason) or None."""
    en=fill(z,legs,t+1,True)
    if en is None: return None
    g=np.array([l[2] for l in legs]); ix=[z.ki(k) for k,_,_ in legs]; sd=[s for _,s,_ in legs]; last=en.copy(); why="time"; q=t+1
    for q in range(t+1,t_out+1):
        c=z.C[q,ix,sd]; last=np.where(np.isnan(c),last,c); v=((last-en)*g).sum()
        if sl is not None and v<=-sl: why="stop"; break
        if tp is not None and v>=tp: why="target"; break
        if stop_fn is not None and stop_fn(z,q): why="signal"; break
    ex=fill(z,legs,min(q+1,374),False)
    if ex is None: ex=np.array([slip(v,-s) for v,s in zip(last,g)])
    return settle(legs,en,ex),q+1,why
def legwise(z,legs,t,t_out=360,leg_sl=None,be=False):
    """short legs each with their own stop (fraction above the sale), resting at the exchange: filled at the stop level or the open if it gapped, 1% worse. be: when one is stopped the other's stop moves to cost."""
    en=fill(z,legs,t+1,True)
    if en is None: return None
    ex=[None]*len(legs); lv=[en[i]*(1+leg_sl) if l[2]<0 and leg_sl else np.inf for i,l in enumerate(legs)]
    for q in range(t+1,t_out+1):
        for i,(k,sd,g) in enumerate(legs):
            if ex[i] is not None or g>0: continue
            h=z.H[q,z.ki(k),sd]
            if h>=lv[i]:
                o=z.O[q,z.ki(k),sd]; ex[i]=max(lv[i],o)*1.01
                if be:
                    for j,l in enumerate(legs):
                        if j!=i and l[2]<0 and ex[j] is None: lv[j]=min(lv[j],max(en[j],z.px(z.C,q,l[0],l[1])*1.02))
    f=fill(z,legs,t_out+1,False)
    if f is None: f=np.array([slip(z.px(z.C,t_out,k,s),-g) for k,s,g in legs])
    return settle(legs,en,np.array([f[i] if e is None else e for i,e in enumerate(ex)])),t_out,"x"
def near_prem(z,t,side,target):
    """strike whose option price is nearest the target premium (out of the money side)"""
    c=z.C[t,:,side]; ok=(z.K>=z.s[t]-25) if side==0 else (z.K<=z.s[t]+25); d_=np.where(ok&~np.isnan(c),abs(c-target),np.inf); return z.K[int(np.argmin(d_))] if np.isfinite(d_).any() else None
