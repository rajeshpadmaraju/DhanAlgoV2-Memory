"""Is the history test fair? (a) the same trades in both data sets, (b) random buys with the lab exits as a baseline."""
import sys; sys.path.insert(0, __file__.rsplit("/",1)[0]); sys.path.insert(0, __file__.rsplit("/",2)[0]+"/new_strategies_2026-12-15")
import hist, random; from hist import *; import statistics as st; from concurrent.futures import ProcessPoolExecutor
U=[x for x in DAYS if x<"2026-12"]; IDS=["S8_ADAPTIVE","S15_HYBRID","S17_STEADY_WALL","S1_FADE_V2","S1_FADE_V4","S10_CANDLE_BREAK","S13_WRITER_FLOW","S9_OI_SURGE","S7_EXPIRY_SCALP"]
def rnd(args):
    x,seed=args; from app.modules.strategies import s10_candle_break as s10; from app.modules.strategies.models import OptionType
    g=random.Random(f"{x}{seed}")
    s10.signal=lambda e,s: (OptionType.CE if g.random()<.5 else OptionType.PE,"random") if g.random()<.03 else None
    return [(t.net_pnl,t.gross_pnl) for t in hist.run(x,["S10_CANDLE_BREAK"])]
if __name__=="__main__":
    from base import lib, load_recording, candles_from_snapshots as cfs
    N="2026-12-15"; s,v=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s,cfs(s),v); lib.DAYS.append(N); lib.TICK_DAYS.append(N)
    D=["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]; sec=lambda z:d.datetime.fromisoformat(z).timestamp()
    P=[];only_h=[];only_r=[]
    for x in D:
        a,o=run(x,IDS),lib.run(x,IDS,day_stop=1000)
        for i in IDS:
            A=[t for t in a if t.strategy==i]; O=[t for t in o if t.strategy==i]; used=set()
            for u in O:
                m=next((t for t in A if t.id not in used and t.strike==u.strike and t.option_type==u.option_type and abs(sec(t.entry_time)-sec(u.entry_time))<=180),None)
                if m: used.add(m.id); P.append((u,m))
                else: only_r.append(u.net_pnl)
            only_h+=[t.net_pnl for t in A if t.id not in used]
    f=lambda z:f"n {len(z)} avg {st.mean(z):+.0f} median {st.median(z):+.0f}"
    print("same trades: recorded",f([u.net_pnl for u,_ in P]),"| history",f([m.net_pnl for _,m in P]),"| buy price history/recorded",f"{st.mean(m.entry_price/u.entry_price-1 for u,m in P):+.2%}","| sale",f"{st.mean(m.exit_price/u.exit_price-1 for u,m in P):+.2%}")
    print("trades only in the recording:",f(only_r),"| only in the history:",f(only_h))
    with ProcessPoolExecutor(8) as p:
        for seed in (1,2,3):
            z=[t for r in p.map(rnd,[(x,seed) for x in U],chunksize=8) for t in r]; print("RANDOM buys, S10's hours and exits",f([a for a,_ in z]),"gross",round(st.mean(b for _,b in z)))
