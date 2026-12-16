"""
FROZEN RULES of the R strategies, chosen on 2025 only (middle settings, not the best ones). `python frozen.py 2025` / one final `R_UNLOCK_2026=1 python frozen.py 2026`.
ar = average day range of the last 14 days. Times are the minute whose close decides; the fill is the next minute's open. All sold legs are covered by a bought leg.
R1 expiry eve    : day before expiry 15:20, sell call +200 / put -200, buy +400 / -400; close expiry day 10:45.
R2 long-run fade : 14-day move to yesterday's close > 1.5 ar -> bet against it at 09:45: sell the option 50 points out on the run's side, buy the one 350 out; close 15:15.
R3 morning range : 09:20 sell +200 / -200, buy +500 / -500; stop at a loss of 20% of the ATM straddle price; close 14:45.
R4 midday trend  : 11:00-13:10 every 5 min, first time NIFTY is > 0.2 ar from its volume-weighted average and in the outer 30% of the day's range: sell the ATM option against the trend, buy 400 further; stop when NIFTY gives back 0.35 ar; close 15:15.
R5 calm day      : 11:15, range so far < 0.55 ar and within 0.15 ar of VWAP: sell the ATM pair, buy +400 / -400; stop 25% of the pair's price; close 15:15.
R6 week hold     : 4 days before expiry 15:20 sell the ATM pair, buy +300 / -300; close expiry day 15:15.
PASS MARK (fixed before 2026 was opened), ALL of:
  (1) 2026 net profit > 0 and profit factor >= 1.25; (2) at least 3 of 4 quarters of 2026 positive; (3) still positive with slippage doubled (1% per leg and side);
  (4) at least 70% of the neighbour settings positive in 2026; (5) t-value >= 1.0 in 2026 and >= 2.0 over both years.
"""
import sys, bench
from sim import *; import sim
from multi1 import hold
Y = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "2025"
def cond(a,n,w): return [(a+n,0,-1),(a-n,1,-1),(a+n+w,0,1),(a-n-w,1,1)]
BASE={"R1":(365,200,200,90),"R2":(14,1.5,30,50,300),"R3":(5,200,300,.2,330),"R4":(.2,.7,400,.35),"R5":(120,.55,.15,400,.25),"R6":(365,0,300,360)}
NEAR={"R1":[(t,n,w,e) for t in(345,365) for n in(150,200,250) for w in(200,250) for e in(60,90,120)],
 "R2":[(N,x,t,nr,wg) for N in(12,14,16) for x in(1.,1.5,2.) for t in(15,30,45) for nr,wg in((0,200),(50,300),(100,300))],
 "R3":[(t,n,w,s,e) for t in(5,10) for n,w in((150,300),(150,350),(200,300),(200,250)) for s in(.15,.2,.3) for e in(330,360)],
 "R4":[(th,rg,w,s) for th in(.15,.2,.25) for rg in(.7,.8) for w in(300,400) for s in(.25,.35,.5)],
 "R5":[(t,r,v,w,s) for t in(105,120,135) for r in(.5,.55,.6) for v in(.15,.2) for w in(300,400) for s in(.2,.25,.3)],
 "R6":[(t,n,w,e) for t in(330,365) for n in(0,50,100) for w in(250,300,350) for e in(300,360)]}
IX={x:i for i,x in enumerate(ALL)}
def ar_(i): return np.mean([np.ptp(day(ALL[j]).s) for j in range(i-14,i)])
def run1(x,r,p,ar=None):
    i=IX[x]; z=day(x); s=z.s
    if r in("R1","R6"):
        need=1 if r=="R1" else 4
        if z.dte!=need or i+need>=len(ALL) or EXP[ALL[i+need]]!=z.exp: return None
        t,n,w,e=p; H=[day(ALL[j]) for j in range(i,i+need+1)]; import multi1
        multi1.D=H; return hold(0,t,cond(z.atm(t),n,w),need,e)
    if i<16: return None
    ar=ar or ar_(i)
    if r=="R2":
        N,q,t,nr,wg=p; m=(day(ALL[i-1]).s[374]-day(ALL[i-1-N]).s[374])/ar
        if abs(m)<=q: return None
        w=-int(np.sign(m)); a=z.atm(t); sd=1 if w>0 else 0; o=trade(z,[(a-w*nr,sd,-1),(a-w*(nr+wg),sd,1)],t)
    elif r=="R3":
        t,n,w,sl,e=p; a=z.atm(t); o=trade(z,cond(a,n,w),t,t_out=e,sl=sl*(z.px(z.C,t,a,0)+z.px(z.C,t,a,1)))
    elif r=="R4":
        th,rg,wg,st=p; o=None
        for t in range(105,240,5):
            dv=(s[t]-z.vwap[t])/ar; lo,hi=s[:t].min(),s[:t].max(); q=(s[t]-lo)/max(hi-lo,1)
            if abs(dv)>th and (q>rg if dv>0 else q<1-rg):
                w=int(np.sign(dv)); a=z.atm(t); sd=1 if w>0 else 0; o=trade(z,[(a,sd,-1),(a-w*wg,sd,1)],t,stop_fn=lambda z,q,e=s[t]:(z.s[q]-e)*w<-st*ar); break
    elif r=="R5":
        t,rr,v,wg,sl=p
        if np.ptp(s[:t+1])>=rr*ar or abs(s[t]-z.vwap[t])>=v*ar: return None
        a=z.atm(t); o=trade(z,[(a,0,-1),(a,1,-1),(a+wg,0,1),(a-wg,1,1)],t,sl=sl*(z.px(z.C,t,a,0)+z.px(z.C,t,a,1)))
    return o and o[0]
def work(x):
    ar=ar_(IX[x]) if IX[x]>=16 else None; o={}
    for r in BASE:
        o[(r,"base")]=run1(x,r,BASE[r],ar)
        for p in NEAR[r]: o[(r,p)]=run1(x,r,p,ar)
    bench.SLIP=sim.slip.__globals__["SLIP"]=.01
    for r in BASE: o[(r,"2x slip")]=run1(x,r,BASE[r],ar)
    sim.slip.__globals__["SLIP"]=.005
    return o
if __name__=="__main__":
    T=days(int(Y)); R=pmap(work,T); import pickle; pickle.dump((T,R),open(f"{B}/data/server/history/r_{Y}.pkl","wb"))
    for r in BASE:
        g=lambda k:[(q[(r,k)],x) for q,x in zip(R,T) if q[(r,k)] is not None]
        v=g("base"); print(stats([a for a,_ in v],f"{r} {Y}",[b for _,b in v])); v=g("2x slip"); print("    ",stats([a for a,_ in v],"double slippage"))
        m=[np.mean([a for a,_ in g(p)]) for p in NEAR[r]]; print(f"     neighbours: {len(m)}, positive {np.mean(np.array(m)>0):.0%}, median avg/trade {np.median(m):+.0f}")
