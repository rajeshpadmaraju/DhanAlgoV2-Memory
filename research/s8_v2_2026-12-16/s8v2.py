"""
S8 V2 on our OWN recordings: can weak fades be avoided (wall shrinking, bought late), and is a calmer exit better?
Real engine, 10 lots, day stop on. 10 recorded days with ticks + 16 Dec up to 12:00. Each variant also with the 30s check moved by 10 and 20 s.
"""
import sys,io,contextlib; R="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research"; sys.path[:0]=[R+"/history",R+"/new_strategies_2026-12-15"]
with contextlib.redirect_stdout(io.StringIO()): import paper_match
from clock_shift import *; import shutil, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from app.modules.strategies import s8_adaptive as s8, indicators as ind
TODAY="2026-12-16"; SP=Path("/private/tmp/claude-501/s/054838970604/scratchpad/today"); REC=lib.REC
lib.REC=SP; s_,v_=load_recording(SP/f"snapshots-{TODAY}.jsonl"); lib._md[TODAY]=(s_,cfs(s_),v_); lib.TICK_DAYS.append(TODAY); lib.DAYS.append(TODAY); lib.load_ticks(TODAY); lib.REC=REC
full[TODAY]=lib._md[TODAY]; DD=D+[TODAY]
take0,exit0=s8._take_fade,s8.structural_exit_reason
def apply(v):
    lock={}; first={}
    async def take(engine,snap,now,reading,decision,signal_type,wall,option_type,oim,wis):
        pe=option_type.value=="PE"; g=-1 if pe else 1; bad=None
        ser=engine._oi_series(wall,"CE" if pe else "PE"); H=list(engine.history)
        if v.get("tie") and oim<1: bad="tie"
        if v.get("wall10") and len(ser)>20 and ser[-21]>0 and ser[-1]/ser[-21]-1<-v["wall10"]: bad="wall"
        if v.get("grow") and (len(ser)<5 or ser[-5]<=0 or ser[-1]/ser[-5]-1<v["grow"]): bad="grow"
        if v.get("chase") and len(H)>10 and (snap.spot-H[-11].spot)*g>v["chase"]: bad="chase"
        key=(now.date(),wall,pe); t=now.timestamp()
        if bad and v.get("lock"): lock[key]=t
        if not bad and v.get("lock") and t-lock.get(key,0)<v["lock"]*60: bad="lock"
        if bad: return
        await take0(engine,snap,now,reading,decision,signal_type,wall,option_type,oim,wis)
    def ex(engine,trade):
        r=exit0(engine,trade)
        if r is None: first.pop(trade.id,None); return None
        ser=engine._oi_series(trade.wall_strike,"CE" if trade.option_type.value=="PE" else "PE")
        if v.get("xfall") and len(ser)>=5 and ser[-1]/ser[-5]-1>-v["xfall"]: return None
        if v.get("xloss") and trade.current_price is not None and trade.current_price<trade.entry_price and trade.current_price>trade.entry_price*(1-v["xloss"]): return None
        if v.get("xnone"): return None
        return r
    s8._take_fade,s8.structural_exit_reason=take,ex
V={"S8 as built":{}, "wall not -1% in 10m":dict(wall10=.01),"wall not -2% in 10m":dict(wall10=.02),"tie not enough":dict(tie=1),
 "not late 10 pts/5m":dict(chase=10),"not late 15 pts/5m":dict(chase=15),"not late 25 pts/5m":dict(chase=25),
 "wall2 + late15":dict(wall10=.02,chase=15),"wall2 + late15 + lock 10m":dict(wall10=.02,chase=15,lock=10),"wall2 + lock 10m":dict(wall10=.02,lock=10),"late15 + lock 10m":dict(chase=15,lock=10),
 "tie + lock 10m":dict(tie=1,lock=10),"tie + wall2 + late15":dict(tie=1,wall10=.02,chase=15),"tie + wall2 + late15 + lock":dict(tie=1,wall10=.02,chase=15,lock=10),
 "exit: wall really -1%":dict(xfall=.01),"exit: wall really -2%":dict(xfall=.02),"exit: never on wall":dict(xnone=1),"exit: not while loss <10%":dict(xloss=.10),
 "wall2 + exit -2%":dict(wall10=.02,xfall=.02),"late15 + exit -2%":dict(chase=15,xfall=.02),"late15 + exit -1%":dict(chase=15,xfall=.01)}
def job(a):
    n,dl=a; apply(V[n])
    for x in DD: lib._md[x]=((full[x][0] if dl is None else shift(x,dl)),)+tuple(full[x][1:])
    return n,dl,{x:[(t.entry_time[11:19],int(t.strike),t.option_type.value,t.signal_type,t.entry_price,t.exit_price,t.exit_reason,round(t.net_pnl)) for t in lib.run(x,["S8_ADAPTIVE"],day_stop=1000)] for x in DD}
if __name__=="__main__":
    with ProcessPoolExecutor(11,mp_context=mp.get_context("fork")) as p: Z={(n,dl):r for n,dl,r in p.map(job,[(n,dl) for n in V for dl in (None,10,20)])}
    import pickle; pickle.dump(Z,open(B+"/data/server/history/s8v2.pkl","wb"))
    tot=lambda r,days=D:sum(t[7] for x in days for t in r[x]); 
    print("10 days column = 3-15 Dec (9 full days with ticks); then per day; then the same with the clock +10s / +20s; today = 16 Dec until 12:00")
    for n in V:
        r=Z[(n,None)]; dy=[sum(t[7] for t in r[x]) for x in D]
        print(f"{n:28s} {tot(r):+8,} n{sum(len(r[x]) for x in D):3d} worst day {min(dy)/1000:+.0f}k | +10s {tot(Z[(n,10)]):+8,} +20s {tot(Z[(n,20)]):+8,} | avg of 3 {round((tot(r)+tot(Z[(n,10)])+tot(Z[(n,20)]))/3):+8,} | today {sum(t[7] for t in r[TODAY]):+7,} | "+" ".join(f"{q/1000:+.0f}" for q in dy))
    for n in ("S8 as built","wall not -2% in 10m","not late 15 pts/5m","wall2 + late15 + lock 10m","exit: wall really -1%","exit: wall really -2%"):
        print("today,",n); [print("   ",*t) for t in Z[(n,None)][TODAY]]
