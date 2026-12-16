"""
S8 against S8 V2 as built (backend 352f4ab) on Dhan's 1-minute history 2022 - 15 Dec 2026. Real engine, 10 lots, day stop on.
PLACEBO: V2 with its weak-signal test replaced by a random one (same wall, 10-minute blocks), tuned to about the same number of trades:
on a losing strategy any rule that trades less loses less, so V2 must beat the placebo, not only S8.
S8's own trades are also split by whether V2's test called them weak at the entry.
"""
import sys; sys.path.insert(0,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/history")
import hist; from hist import *; import statistics as st, random, multiprocessing as mp, math
from concurrent.futures import ProcessPoolExecutor
from app.modules.strategies import s8_adaptive as s8, s8_adaptive_v2 as v2
hist.CACHE=CACHE=B+"/data/server/history/cache5"; os.makedirs(CACHE,exist_ok=True)
DAYS[:]=[x for x in DAYS if x not in("2022-10-24","2024-11-01")]                     # evening-only sessions
MISSING=["2022-02-08","2023-01-23","2024-01-11"]                                    # download failed
for x in ("2024-01-05","2024-01-08","2024-01-09","2024-01-10"): hist.EXP[x]="2024-01-11"   # its expiry day is one of them
_raw=hist.raw
def raw(day):                                                                       # OI in lots of its time (only ratios matter to S8)
    m=_raw(day); used=65 if day>="2025-12-31" else 75; lot=50 if day<"2024-04-26" else 25 if day<"2024-12-27" else used
    return m if lot==used else {t:{k:{s:v[:4]+(round(v[4]*used/lot),)+v[5:] for s,v in q.items()} for k,q in r.items()} for t,r in m.items()}
hist.raw=raw
_take=s8._take_fade; _weak=v2.weak_reason; _block=v2.entry_block; P={"p":None,"seed":0}; CNT=[0,0]
async def take(engine,snap,now,reading,decision,signal_type,wall,option_type,oim,wis):
    n=len(engine.open_trades); await _take(engine,snap,now,reading,decision,signal_type,wall,option_type,oim,wis)
    if len(engine.open_trades)>n:
        ser=engine._oi_series(wall,"CE" if option_type.value=="PE" else "PE"); w=_weak(v2.wall_change(ser),v2.points_gone(engine,snap,option_type))
        engine.open_trades[-1].notes.append("TAG "+("wall" if w and w[0]=="s" else "late" if w else "good"))
s8._take_fade=take
def block(engine,now,wall,option_type,weak):
    if P["p"] is not None: weak="x" if random.Random(f"{P['seed']}|{now.date()}|{wall}|{option_type.value}|{(now.hour*60+now.minute)//10}").random()<P["p"] else None
    return _block(engine,now,wall,option_type,weak)
v2.entry_block=block
def job(a):
    x,p,seed=a; P["p"],P["seed"]=p,seed; ids=["S8_ADAPTIVE","S8_ADAPTIVE_V2"] if p is None else ["S8_ADAPTIVE_V2"]
    return [(x,t.strategy[12:] or "S8",t.entry_time[11:19],t.strike,t.option_type.value,t.signal_type.split("_")[-2],round(t.net_pnl),t.exit_reason,next((n[4:] for n in t.notes if n.startswith("TAG")),"")) for t in hist.run(x,ids)]
def line(T,lab):
    v=[t[6] for t in T]; n=len(v); m=st.mean(v); eq=dd=pk=0
    for q in v: eq+=q; pk=max(pk,eq); dd=max(dd,pk-eq)
    return f"{lab:34s} n {n:5d} won {sum(q>0 for q in v)/n:4.0%} avg {m:+7,.0f} total {sum(v):+12,} t {m/st.stdev(v)*n**.5:+5.1f} max fall {dd:,}"
if __name__=="__main__":
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: list(p.map(hist.load,DAYS,chunksize=1))
    hist.context_days(); C=mp.get_context("fork")
    with ProcessPoolExecutor(12,mp_context=C) as p:
        go=lambda pr,s:[t for r in p.map(job,[(x,pr,s) for x in DAYS],chunksize=8) for t in r]
        R=go(None,0); A=[t for t in R if t[1]=="S8"]; V=[t for t in R if t[1]!="S8"]
        lo,hi=0.,.8; fades=lambda T:sum(t[5]!="MOMO" for t in T); goal=fades(V)
        for _ in range(6):
            mid=(lo+hi)/2; n=fades(go(mid,1)); lo,hi=(mid,hi) if n>goal else (lo,mid)
        Z=[go((lo+hi)/2,s) for s in range(2,22)]
    pickle.dump((A,V,Z),open(B+"/data/server/history/s8v2_5y.pkl","wb")); print(len(DAYS),"days",DAYS[0],DAYS[-1],"| placebo skip share",round((lo+hi)/2,3))
