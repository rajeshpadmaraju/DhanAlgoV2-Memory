"""
Five years (2022 - 15 Dec 2026), real engine: S8, S15, S17 as built and with one target and one stop on every trade (nothing else but the 15:00 close).
Started by night_run.sh while the user sleeps. Result: results_night.txt. `night_run.py test` only times a few days.
"""
from engine25 import *
import five_years as F; from five_years import *
_load=hist.load; MEM={}
def load1(x):
    if x not in MEM: MEM.clear(); MEM[x]=_load(x)
    return MEM[x]
hist.load=load1
G=[("as built",None,None),("+2/-5",.02,.05),("+2/-3",.02,.03),("+3/-5",.03,.05),("+5/-5",.05,.05),("+5/-10",.05,.10),("+10/-5",.10,.05),("+2/-10",.02,.10)]
def day1(x):
    o={}
    for n,tg,sl in G:
        X["tg"],X["st"]=tg,sl; o[n]=[(x,t.strategy,t.entry_time[11:19],round(t.net_pnl),t.exit_reason) for t in hist.run(x,sorted(IDS))]
    X["tg"]=None; return o
if __name__=="__main__":
    import time; T=DAYS if "test" not in sys.argv else DAYS[100:1200:46]; t0=time.time(); hist.context_days()
    with ProcessPoolExecutor(10,mp_context=mp.get_context("fork")) as p: R=list(p.map(day1,T,chunksize=1 if len(T)<100 else 4))
    if len(T)<100: s=time.time()-t0; print(len(T),"days in",round(s),"s -> all",len(DAYS),"days about",round(s/len(T)*len(DAYS)/60),"minutes"); sys.exit()
    pickle.dump(R,open(B+"/data/server/history/night_run.pkl","wb")); print(len(T),"days, finished",d.datetime.now().strftime("%d %b %H:%M"))
    for i in ("S8_ADAPTIVE","S15_HYBRID","S17_STEADY_WALL"):
        print("\n##",i,"10 lots, after charges")
        for n,_,_ in G:
            v=[t for o in R for t in o[n] if t[1]==i]; p=[t[3] for t in v]; by={}; w=[q for q in p if q>0]; l=[q for q in p if q<=0]
            for t in v: by[t[0][:4]]=by.get(t[0][:4],0)+t[3]
            print(f"{n:9s} n {len(p)} won {len(w)/len(p):.0%} (needs {-st.mean(l)/(st.mean(w)-st.mean(l)):.0%}) avg {st.mean(p):+,.0f} total {sum(p):+,} t {st.mean(p)/st.stdev(p)*len(p)**.5:+.1f} | "+" ".join(f"{y} {a/1000:+.0f}k" for y,a in sorted(by.items())))
    sys.stdout.flush(); import subprocess; subprocess.run([sys.executable,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/limits_10days_2026-12-17/night_overlay.py"])      # second part: outer limits on all strategies
