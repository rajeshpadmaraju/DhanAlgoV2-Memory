"""
Five years: would the user's way of selling have helped S8? Every fade rests one limit sell at +x% (S8's own quiet-range code), with or without S8's
wall-collapse exit, with the 30% or a 10% premium stop. And S8's signal itself: NIFTY's move in the trade's direction after the buy, without any option cost.
"""
import five_years as F; from five_years import *; import dataclasses
E=s8.structural_exit_reason; _load=hist.load; MEM={}
def load1(x):
    if x not in MEM: MEM.clear(); MEM[x]=_load(x)
    return MEM[x]
hist.load=load1
G=[(None,1,None)]+[(tg,w,s) for tg in (.02,.05,.10) for w in (1,0) for s in (None,.10)]
TR=[]
def day1(x):
    S=hist.load(x)[0]; ep=[d.datetime.fromisoformat(s.ts).timestamp() for s in S]; m=[]
    for t in TR:
        if t[0]!=x: continue
        e=d.datetime.fromisoformat(f"{x}T{t[2]}+05:30").timestamp(); i=bisect.bisect_right(ep,e+1)-1; g=1 if t[4]=="CE" else -1; r=[]
        for q in (5,10,15,30,60): j=bisect.bisect_right(ep,e+q*60+1)-1; r.append((S[j].spot-S[i].spot)*g if ep[j]>=e+q*60-60 else None)
        m.append((x,t[5],t[8],r))
    keep=(cfg.S8_QUIET_TARGET_PCT,cfg.S8_QUIET_RANGE_UNITS,cfg.S8_PARAMS); info=cfg.STRATEGY_REGISTRY["S8_ADAPTIVE"]; o={}
    for tg,w,s in G:
        cfg.S8_QUIET_TARGET_PCT,cfg.S8_QUIET_RANGE_UNITS=(tg,999.) if tg else keep[:2]
        cfg.S8_PARAMS=dataclasses.replace(keep[2],sl_premium_pct=s) if s else keep[2]; cfg.STRATEGY_REGISTRY["S8_ADAPTIVE"]=dataclasses.replace(info,params=cfg.S8_PARAMS) if dataclasses.is_dataclass(info) else info.model_copy(update={"params":cfg.S8_PARAMS})
        s8.structural_exit_reason=E if w else (lambda e,t:None)
        o[(tg,w,s)]=[(x,round(t.net_pnl),t.entry_price,t.exit_reason) for t in hist.run(x,["S8_ADAPTIVE"]) if "MOMO" not in t.signal_type]
    cfg.S8_QUIET_TARGET_PCT,cfg.S8_QUIET_RANGE_UNITS,cfg.S8_PARAMS=keep; cfg.STRATEGY_REGISTRY["S8_ADAPTIVE"]=info; s8.structural_exit_reason=E
    return m,o
if __name__=="__main__":
    TR[:]=pickle.load(open(B+"/data/server/history/s8v2_5y_main.pkl","rb"))[0]; hist.context_days()
    with ProcessPoolExecutor(10,mp_context=mp.get_context("fork")) as p: R=list(p.map(day1,DAYS,chunksize=4))
    M=[q for m,_ in R for q in m]; print("NIFTY points in the trade's direction after S8 buys (5, 10, 15, 30, 60 min): average (t-value)")
    for lab,f in (("all fades",lambda q:q[1]!="MOMO"),("expiry momentum",lambda q:q[1]=="MOMO"),("fades V2 calls good",lambda q:q[2]=="good" and q[1]!="MOMO"),("shrinking wall",lambda q:q[2]=="wall"),("late",lambda q:q[2]=="late")):
        r=[]
        for k in range(5): v=[q[3][k] for q in M if f(q) and q[3][k] is not None]; r.append(f"{st.mean(v):+.2f} ({st.mean(v)/st.stdev(v)*len(v)**.5:+.1f})")
        print(f"  {lab:22s} n {sum(f(q) for q in M):5d} | "+" | ".join(r))
    for g in G:
        T=[t for _,o in R for t in o[g]]; v=[t[1] for t in T]; by={}
        for t in T: by[t[0][:4]]=by.get(t[0][:4],0)+t[1]
        print(f"fades, sell at {'S8 as built' if not g[0] else f'+{g[0]:.0%}':12s} wall exit {'on ' if g[1] else 'off'} stop {g[2] or .3:.0%} | n {len(v)} won {sum(q>0 for q in v)/len(v):.0%} avg {st.mean(v):+,.0f} total {sum(v):+,} t {st.mean(v)/st.stdev(v)*len(v)**.5:+.1f} | "+" ".join(f"{y} {a/1000:+.0f}k" for y,a in sorted(by.items())))
    print("average buy price",round(st.mean(t[2] for _,o in R for t in o[G[0]])))
