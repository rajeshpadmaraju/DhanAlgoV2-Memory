"""Last 10 trading days (3-16 Dec 2026), every strategy, 72 stop/target pairs. Real engine on our own 30s snapshots and live ticks, 10 lots, day stop of today's rules."""
from overlay import *
R="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research"; sys.path[:0]=[R+"/history",R+"/new_strategies_2026-12-15"]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import paper_match; from clock_shift import *
import base, dataclasses, pickle, json, multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor; from pathlib import Path
import app.modules.strategies.replay as rp
N="2026-12-16"; keep=lib.REC; lib.REC=Path(B+"/data/server/recordings"); s_,v_=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s_,cfs(s_),v_); lib.TICK_DAYS.append(N); lib.load_ticks(N); lib.REC=keep; full[N]=lib._md[N]
D10=D+[N]; P=base.b.PRIMED; cls=type(next(iter(P.days.values()))); fs={f.name for f in dataclasses.fields(cls)}; OWN=dict(P.days)
SRV={r["date"]:cls(**{k:v for k,v in r.items() if k in fs}) for r in json.load(open("/private/tmp/claude-501/s/054838970604/scratchpad/days.json"))}
IDS=[i for i in rp.DETECTORS if i!="S6_IC_STRANGLE"]
SL=[None,.02,.03,.05,.07,.10,.15,.20]; TG=[None,.02,.03,.05,.07,.10,.15,.20,.30]
def job(a):
    x,sl,tg,dl=a; L["sl"],L["tg"]=sl,tg; HIT.clear(); P.days=SRV if x>="2026-12-11" else OWN                  # S8 on the server had the server's own previous days
    lib._md[x]=full[x] if dl is None else (shift(x,dl),)+tuple(full[x][1:])
    return a,[(t.strategy,t.entry_time[11:19],int(t.strike),t.option_type.value,t.quantity,t.entry_price,t.exit_time[11:19],t.exit_price,t.exit_reason,round(t.net_pnl,2),HIT.get(t.id,"own")) for t in lib.run(x,IDS,day_stop=1000)]
if __name__=="__main__":
    for x in D10: lib.load_ticks(x)
    J=[(x,sl,tg,None) for sl in SL for tg in TG for x in D10]
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: Z=dict(p.map(job,J,chunksize=4))
    pickle.dump(Z,open(B+"/data/server/history/limits10.pkl","wb")); print(len(Z),"day runs")
