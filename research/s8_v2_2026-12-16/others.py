"""The same weak-signal check + 10-minute pause on S15, S16, S17 (own recordings, real engine, six clocks)."""
from s8v2 import *
from app.modules.strategies import s15_hybrid as s15, s17_steady_wall as s17
I=["S15_HYBRID","S16_HYBRID_GROWTH","S17_STEADY_WALL"]; t15,t17=s15._take_fade,s17._take; CL=(None,5,10,15,20,25)
def weak(lock,engine,snap,now,sid,wall,pe,ser,on):
    if not on: return False
    H=list(engine.history); g=-1 if pe else 1; key=(sid,now.date(),wall,pe); t=now.timestamp()
    bad=(len(ser)>20 and ser[-21]>0 and ser[-1]/ser[-21]-1<-.02) or (len(H)>10 and (snap.spot-H[-11].spot)*g>15)
    if bad: lock[key]=t; return True
    return t-lock.get(key,0)<600
def job2(a):
    on,dl=a; lock={}
    async def a15(engine,snap,now,reading,decision,variant,kind,wall,ot,oim,wis,series):
        if not weak(lock,engine,snap,now,variant.strategy_id,wall,ot.value=="PE",series,on): await t15(engine,snap,now,reading,decision,variant,kind,wall,ot,oim,wis,series)
    async def a17(engine,snap,now,sig,wall,ot,atm,oim,wis,series):
        if not weak(lock,engine,snap,now,"S17",wall,ot.value=="PE",series,on): await t17(engine,snap,now,sig,wall,ot,atm,oim,wis,series)
    s15._take_fade,s17._take=a15,a17
    for x in DD: lib._md[x]=((full[x][0] if dl is None else shift(x,dl)),)+tuple(full[x][1:])
    return on,dl,{x:[(t.strategy,t.entry_time[11:19],t.strike,t.option_type.value,round(t.net_pnl)) for t in lib.run(x,I,day_stop=1000)] for x in DD}
if __name__=="__main__":
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: Z={(on,dl):r for on,dl,r in p.map(job2,[(on,dl) for on in (0,1) for dl in CL])}
    for i in I:
        for on in (0,1):
            day=lambda x,dl:sum(t[4] for t in Z[(on,dl)][x] if t[0]==i); q=[sum(day(x,dl) for x in D) for dl in CL]; n=sum(t[0]==i for x in D for t in Z[(on,None)][x])
            print(f"{i:18s} {'with pause' if on else 'as built  '} 9 days {q[0]:+8,} n{n} worst {min(day(x,None) for x in D):+8,} | six clocks avg {st.mean(q):+9,.0f} {[round(v/1000) for v in q]} | to 12:00 today {day(TODAY,None):+7,} | days {[round(day(x,None)/1000) for x in D]}")
        g=[st.mean(sum(t[4] for t in Z[(1,c)][x] if t[0]==i)-sum(t[4] for t in Z[(0,c)][x] if t[0]==i) for c in CL) for x in D]; print("    gain per day",round(st.mean(g)),"se",round(st.stdev(g)/3))
