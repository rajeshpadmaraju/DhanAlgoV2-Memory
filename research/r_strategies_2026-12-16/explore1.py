"""2025 only: what does NIFTY and its option premium actually do, by time of day, day type, days to expiry?"""
from bench import *
T=days(2025); D=[day(x) for x in T]; S=np.array([z.s for z in D]); op=S[:,0]; cl=S[:,374]
print("days",len(T),"short days",[z.x for z in D if z.n<370]); print("daily range avg",np.mean(S.max(1)-S.min(1)),"abs(close-open)",np.mean(abs(cl-op)))
ret=lambda a,b:S[:,b]-S[:,a]; cor=lambda a,b:np.corrcoef(a,b)[0,1]
gap=np.r_[0,op[1:]-cl[:-1]]
print("gap vs rest of day",cor(gap[1:],(cl-op)[1:]))
for a,b,c in ((0,15,375),(0,30,375),(0,60,375),(0,120,375),(0,180,374),(0,15,60),(0,30,90),(0,60,180),(0,225,374),(0,315,374),(15,60,374),(285,330,374)):
    c=min(c,374); r1,r2=ret(a,b),ret(b,c); g=np.abs(r1)>np.median(np.abs(r1)); print(f"move {a}-{b} vs {b}-{c}: corr {cor(r1,r2):+.2f}; sign-follow points all {np.mean(np.sign(r1)*r2):+.1f}, when first move is big {np.mean((np.sign(r1)*r2)[g]):+.1f} (t {np.mean((np.sign(r1)*r2)[g])/np.std((np.sign(r1)*r2)[g])*g.sum()**.5:+.1f})")
print("overnight by weekday, close->open mean",{w:round(np.mean([op[i+1]-cl[i] for i in range(len(T)-1) if d.date.fromisoformat(T[i]).weekday()==w]),1) for w in range(5)})
print("daily close-close autocorr",cor(np.diff(cl)[:-1],np.diff(cl)[1:]))
print("\nATM straddle sold at t, held to t2: avg points kept (no cost), by days to expiry")
tt=[5,15,45,75,105,135,165,195,225,255,285,315,345,370]
for dt in range(0,5):
    Z=[z for z in D if z.dte==dt]; row=[]
    for a,b in zip(tt,tt[1:]):
        v=[]
        for z in Z:
            k=z.atm(a); p=[z.px(z.C,q,k,sd) for q in (a,b) for sd in (0,1)]
            if not np.isnan(p).any(): v.append(p[0]+p[1]-p[2]-p[3])
        row.append(f"{np.mean(v):+5.1f}")
    v=[];e=[]
    for z in Z:
        k=z.atm(5); p=[z.px(z.C,q,k,sd) for q in (5,370) for sd in (0,1)]
        if not np.isnan(p).any(): v.append(p[0]+p[1]-p[2]-p[3]); e.append(p[0]+p[1])
    print("dte",dt,"days",len(Z),"legs:",*row,f"| whole day {np.mean(v):+.1f} sd {np.std(v):.0f} median {np.median(v):+.1f} win {np.mean(np.array(v)>0):.0%} of premium {np.mean(e):.0f}")
print("\novernight straddle 15:25 -> 09:20 next day (same expiry), by dte at the sale")
for dt in range(1,5):
    v=[];c=[];q=[]
    for i in range(len(D)-1):
        a,b=D[i],D[i+1]
        if a.dte!=dt or b.exp!=a.exp: continue
        k=a.atm(370); p=[a.px(a.C,370,k,0),a.px(a.C,370,k,1),b.px(b.C,5,k,0),b.px(b.C,5,k,1)]
        if not np.isnan(p).any(): v.append(p[0]+p[1]-p[2]-p[3]); c.append(p[2]-p[0]); q.append(p[3]-p[1])
    print("dte",dt,"n",len(v),f"straddle kept {np.mean(v):+.1f} sd {np.std(v):.0f} win {np.mean(np.array(v)>0):.0%} | long CE {np.mean(c):+.1f} long PE {np.mean(q):+.1f}")
