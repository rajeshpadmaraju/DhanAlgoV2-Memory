import sys, statistics, io, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import sim2
from sim2 import TICK, ALL, DAYS, mkt, net
def run3(t, max_down=0.03, wait=3, c=0.01, stop=0.05, through=0.05):
    e,h,x=t["entry"],t["hold"],t["exit"]
    if t["reason"]!="wall_collapse_exit" or x>=e: return x,"as_now",h,True
    sig=None
    for dt,px in t["path"]:
        if dt<h: continue
        if sig is None:
            sig=px
            if 1-sig/e>max_down: return x,"as_now",h,True
            lim=e*(1+c); continue
        if px>=lim+through: return round(lim,2),"bounce",dt,False
        if px<=sig*(1-stop): return mkt(px),"stop",dt,False
        if dt>=h+wait*60: return mkt(px),"timeout",dt,False
    return x,"as_now",h,True
def ev(trades,**kw):
    per={};rows=[]
    for t in trades:
        f,why,dt,same=run3(t,**kw); n=t["net"] if same else net(t,f)
        per[t["day"]]=per.get(t["day"],0)+n; rows.append((t,f,why,dt,n))
    return sum(per.values()),per,rows
BASE=sum(t["net"] for t in TICK); BP={d:sum(t["net"] for t in TICK if t["day"]==d) for d in DAYS}
grid=[dict(max_down=m,wait=w,c=c,stop=s) for m in (.02,.03,.04,.05) for w in (2,3,5) for c in (.003,.01,.02) for s in (.03,.05,.08)]
res=[]
for g in grid:
    tot,per,rows=ev(TICK,**g); res.append((tot-BASE,g,per,rows))
d=[r[0] for r in res]
print(f"Refined rule (wait only when <= max_down below entry at the signal): {sum(x>0 for x in d)}/{len(d)} settings better, median {statistics.median(d):+,.0f}, worst {min(d):+,.0f}, best {max(d):+,.0f}")
for key,vals in (("max_down",(.02,.03,.04,.05)),("wait",(2,3,5)),("c",(.003,.01,.02)),("stop",(.03,.05,.08))):
    print("   median by",key,{v:round(statistics.median(r[0] for r in res if r[1][key]==v)) for v in vals})
pick=dict(max_down=.03,wait=3,c=.01,stop=.05)
tot,per,rows=ev(TICK,**pick)
print(f"\nPICK max_down 3%, wait 3m, limit entry+1%, stop 5%: {tot:+,.0f} vs {BASE:+,.0f} ({tot-BASE:+,.0f}) | "+" ".join(f"{d_[8:]}:{per[d_]-BP[d_]:+,.0f}" for d_ in DAYS))
for t,f,why,dt,n in rows:
    if why!="as_now": print(f'   {t["day"][8:]} {t["entry_time"][11:16]} {int(t["strike"])}{t["opt"]} entry {t["entry"]:.2f}: now {t["exit"]:.2f} ({t["net"]:+,.0f}) -> {why} @ {f:.2f} after {dt-t["hold"]:.0f}s ({n:+,.0f}), change {n-t["net"]:+,.0f}')
wins_now=sum(t["net"]>0 for t in TICK); wins_new=sum(r[4]>0 for r in rows)
print(f"   winning trades {wins_now}/37 -> {wins_new}/37")
print("\nLeave-one-day-out (tune on 4 days, apply to the 5th):")
oos=0
for day in DAYS:
    tr=[t for t in TICK if t["day"]!=day]; te=[t for t in TICK if t["day"]==day]
    best=max(grid,key=lambda g: ev(tr,**g)[0]); delta=ev(te,**best)[0]-sum(t["net"] for t in te); oos+=delta
    print(f"   {day[8:]}: {best} -> {delta:+,.0f}")
print(f"   out-of-sample total {oos:+,.0f}")
OLD=[t for t in ALL if t["src"]!="ticks"]
tot,per,rows=ev(OLD,**pick); b=sum(t["net"] for t in OLD)
print(f"\n1-2 Dec (30s data, 8 trades): {tot:+,.0f} vs {b:+,.0f} ({tot-b:+,.0f}); changed: "+", ".join(f'{r[0]["day"][8:]} {r[0]["entry_time"][11:16]} {r[2]} {r[4]-r[0]["net"]:+,.0f}' for r in rows if r[2]!="as_now"))
