"""Five years: every strategy with outer stop/target limits on top of its own exits (overlay.py). Called at the end of night_run.py at 04:00. `test` only times a few days."""
from overlay import *
sys.path.insert(0,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/s8_v2_2026-12-16")
import five_years as F; from five_years import *
import app.modules.strategies.replay as rp
IDS=[i for i in rp.DETECTORS if i not in("S6_IC_STRANGLE","S3_PCR_SCALP")]; _load=hist.load; MEM={}
def load1(x):
    if x not in MEM: MEM.clear(); MEM[x]=_load(x)
    return MEM[x]
hist.load=load1; PAIRS=[(None,None),(.05,.10),(.05,None),(.10,None),(.15,None),(.20,None),(.20,.20),(.15,.30),(.07,.20),(None,.10),(.10,.20)]
def day2(x):
    o={}
    for sl,tg in PAIRS: L["sl"],L["tg"]=sl,tg; o[(sl,tg)]=[(x,t.strategy,round(t.net_pnl),t.quantity,t.entry_price,t.exit_price,t.exit_fill_type) for t in hist.run(x,IDS)]
    return o
if __name__=="__main__":
    import time; T=DAYS if "test" not in sys.argv else DAYS[100:1200:92]; t0=time.time(); hist.context_days()
    with ProcessPoolExecutor(10,mp_context=mp.get_context("fork")) as p: R=list(p.map(day2,T,chunksize=1 if len(T)<100 else 4))
    if len(T)<100: s=time.time()-t0; print(len(T),"days in",round(s),"s -> five years about",round(s/len(T)*len(DAYS)/60),"minutes"); sys.exit()
    pickle.dump(R,open(B+"/data/server/history/night_overlay.pkl","wb")); f=lambda v:"-" if v is None else f"{v:.0%}"; out=open(__file__.rsplit("/",1)[0]+"/results_night_overlay.txt","w")
    print(len(T),"days",T[0],T[-1],"| 10 lots, after charges, thousand rupees; finished",d.datetime.now().strftime("%d %b %H:%M"),file=out); print(f"{'stop/target':20s} "+" ".join(f"{f(a)+'/'+f(b):>9s}" for a,b in PAIRS),file=out)
    for i in IDS:
        v={q:[t[2] for o in R for t in o[q] if t[1]==i] for q in PAIRS}
        if v[(None,None)]: print(f"{i:20s} "+" ".join(f"{sum(v[q])/1000:+9,.0f}" for q in PAIRS)+f" | per trade "+" ".join(f"{st.mean(v[q]):+,.0f}" for q in PAIRS)+f" | trades {len(v[(None,None)])}",file=out)
    for y in ("2022","2023","2024","2025","2026"): print(f"all, {y:14s} "+" ".join(f"{sum(t[2] for o in R for t in o[q] if t[0][:4]==y)/1000:+9,.0f}" for q in PAIRS),file=out)
    live=lambda t:t[2]+t[3]*t[4]*.004+(t[3]*t[5]*.004 if t[6]!="limit" else 0)      # about what real fills cost: buys 0.4% and market sales 0.4% better than paper (paper-vs-live study)
    print("\nsame trades with live-like fills (approximation), per trade",file=out)
    for i in IDS:
        v={q:[live(t) for o in R for t in o[q] if t[1]==i] for q in PAIRS}
        if v[(None,None)]: print(f"{i:20s} "+" ".join(f"{st.mean(v[q]):+9,.0f}" for q in PAIRS),file=out)
    out.close()
