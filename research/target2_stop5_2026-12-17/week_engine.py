"""This week in the real engine: S8, S15, S17 as they ran, and with +2% / -5% on every trade, extra trades included."""
from engine25 import *
import sys; R="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research"; sys.path[:0]=[R+"/history",R+"/new_strategies_2026-12-15"]
from hist import *; import base, dataclasses; from base import lib, load_recording, candles_from_snapshots as cfs
from pathlib import Path
P=base.b.PRIMED; cls=type(next(iter(P.days.values()))); fs={f.name for f in dataclasses.fields(cls)}; ROWS=json.load(open("/private/tmp/claude-501/s/054838970604/scratchpad/days.json"))
lib.REC=Path(B+"/data/server/recordings"); out={}
for x,stop in (("2026-12-14",1500),("2026-12-15",1000),("2026-12-16",1000)):
    s,v=load_recording(lib.REC/f"snapshots-{x}.jsonl"); lib._md[x]=(s,cfs(s),v); 
    if x not in lib.TICK_DAYS: lib.TICK_DAYS.append(x)
    P.days={r["date"]:cls(**{k:v for k,v in r.items() if k in fs}) for r in ROWS if r["date"]<x}
    for nm,tg,sl in (("as it ran",None,None),("+2/-5",.02,.05)):
        X["tg"],X["st"]=tg,sl; out[(x,nm)]=lib.run(x,sorted(IDS),day_stop=stop)
for i in ("S8_ADAPTIVE","S15_HYBRID","S17_STEADY_WALL"):
    print("\n##",i)
    for nm in ("as it ran","+2/-5"):
        T=[(x,t) for x in ("2026-12-14","2026-12-15","2026-12-16") for t in out[(x,nm)] if t.strategy==i]; print(f" {nm}: {len(T)} trades, won {sum(t.net_pnl>0 for _,t in T)}, total {sum(t.net_pnl for _,t in T):+,.0f} | "+" ".join(f"{x[8:]}: {sum(t.net_pnl for y,t in T if y==x):+,.0f} ({sum(y==x for y,_ in T)})" for x in ("2026-12-14","2026-12-15","2026-12-16")))
        for x,t in T: print(f"    {x[8:]} {t.entry_time[11:19]} {t.strike:.0f} {t.option_type.value} {t.quantity} {t.entry_price:.2f} -> {t.exit_price:.2f} at {t.exit_time[11:19]} {t.exit_reason} {t.net_pnl:+,.0f}")
