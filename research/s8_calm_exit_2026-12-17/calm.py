"""
S8 with a calmer wall exit. Own recordings: 3-16 Dec 2026 (10 days, ticks) and 17 Dec so far. Real engine, 10 lots, day stop on.
Now: sell when the wall's OI dipped twice net in 2 minutes, however little. Calm(x, b): sell when the wall's OI is x below its best since the buy, or (b) NIFTY is beyond the wall.
Stop 30%, spot stop 25 beyond the wall, targets and time exit stay. Each version with the 30s check moved by 0-25 s.
"""
import sys; sys.path.insert(0,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/limits_10days_2026-12-17")
from grid import *; import statistics as st; from app.modules.strategies import s8_adaptive as s8
T17="2026-12-17"; k=lib.REC; lib.REC=Path("/private/tmp/claude-501/s/054838970604/scratchpad/today17"); s_,v_=load_recording(lib.REC/f"snapshots-{T17}.jsonl"); lib._md[T17]=(s_,cfs(s_),v_); lib.TICK_DAYS.append(T17); lib.load_ticks(T17); lib.REC=k; full[T17]=lib._md[T17]
E0=s8.structural_exit_reason; BEST={}
def rule(v):
    if v is None: return E0
    x,b,both=v
    def f(engine,trade):
        pe=trade.option_type.value=="PE"; ser=engine._oi_series(trade.wall_strike,"CE" if pe else "PE")
        if not ser: return None
        BEST[trade.id]=m=max(BEST.get(trade.id,0),ser[-1]); sp=engine.history[-1].spot
        if b and (sp>trade.wall_strike if pe else sp<trade.wall_strike): return "wall_collapse_exit"
        return "wall_collapse_exit" if x and ser[-1]<m*(1-x) and (not both or E0(engine,trade)) else None
    return f
V={"S8 now":None,"fell 0.5% or broken":(.005,1,0),"fell 1% or broken":(.01,1,0),"fell 1.5% or broken":(.015,1,0),"fell 2% or broken":(.02,1,0),"fell 3% or broken":(.03,1,0),"fell 1%, no level check":(.01,0,0),"fell 2%, no level check":(.02,0,0),"two dips and fell 0.5%, or broken":(.005,1,1),"two dips and fell 1%, or broken":(.01,1,1),"only when broken":(None,1,0)}
CL=(None,5,10,15,20,25)
def jobc(a):
    n,dl=a; s8.structural_exit_reason=rule(V[n]); o={}; L["sl"]=L["tg"]=None
    for x in D10+[T17]:
        P.days={k:v for k,v in (SRV if x>="2026-12-11" else OWN).items() if k<x}; lib._md[x]=full[x] if dl is None else (shift(x,dl),)+tuple(full[x][1:]); BEST.clear()
        o[x]=[(t.entry_time[11:19],int(t.strike),t.option_type.value,t.signal_type,t.entry_price,t.exit_time[11:19],t.exit_price,t.exit_reason,round(t.net_pnl)) for t in lib.run(x,["S8_ADAPTIVE"],day_stop=1000)]
    return n,dl,o
if __name__=="__main__":
    for x in D10: lib.load_ticks(x)
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: Z={(n,dl):o for n,dl,o in p.map(jobc,[(n,dl) for n in V for dl in CL])}
    pickle.dump(Z,open(B+"/data/server/history/calm.pkl","wb")); day=lambda n,dl,x:sum(t[-1] for t in Z[(n,dl)][x])
    for n in V:
        q=[sum(day(n,c,x) for x in D10) for c in CL]; dd=[day(n,None,x) for x in D10]; g=[st.mean(day(n,c,x)-day("S8 now",c,x) for c in CL) for x in D10]
        print(f"{n:34s} 10 days {q[0]:+8,} ({sum(len(Z[(n,None)][x]) for x in D10)}) worst day {min(dd):+7,} | six clocks avg {st.mean(q):+8,.0f} better than now in {sum(a>sum(day('S8 now',c,x) for x in D10) for a,c in zip(q,CL))}/6 | gain/day {st.mean(g):+6,.0f} se {st.stdev(g)/10**.5:,.0f} up {sum(a>1 for a in g)} down {sum(a<-1 for a in g)} | today {day(n,None,T17):+7,} | "+" ".join(f"{v/1000:+.0f}" for v in dd))
    for n in ("S8 now","fell 1% or broken","fell 2% or broken"): print(n,Z[(n,None)][T17])
