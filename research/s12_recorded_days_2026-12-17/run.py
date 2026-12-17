"""
S12_SNAP_BACK on every day we recorded ourselves (1-17 Dec 2026, 13 days). Real engine, 30s snapshots + live ticks, 10 lots, today's
rules and day stop (Rs 1,000 per lot). Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import os; os.environ["TZ"]="Asia/Kolkata"
import sys, io, json, contextlib, dataclasses, datetime as dt, bisect, pickle
from pathlib import Path
H=Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/"history"),str(H.parent/"new_strategies_2026-12-15")]
sys.path.insert(0,"/Users/rajesh/Developer/DhanAlgoBackendV2")
with contextlib.redirect_stdout(io.StringIO()):
    import paper_match; from clock_shift import *
import base
B="/Users/rajesh/Developer/DhanAlgoBackendV2"; keep=lib.REC; lib.REC=Path(B+"/data/server/recordings")
for N in ("2026-12-16","2026-12-17"):
    s_,v_=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s_,cfs(s_),v_); lib.TICK_DAYS.append(N); lib.load_ticks(N)
lib.REC=keep
for x in ("2026-12-01","2026-12-02"): full[x]=lib.market(x)
for x in ("2026-12-16","2026-12-17"): full[x]=lib._md[x]
DAYS=sorted(full); P=base.b.PRIMED; cls=type(next(iter(P.days.values()))); fs={f.name for f in dataclasses.fields(cls)}; OWN=dict(P.days)
SRV={r["date"]:cls(**{k:v for k,v in r.items() if k in fs}) for r in json.load(open(Path(__file__).resolve().parent/"server_days.json"))}
S="S12_SNAP_BACK"
def go(x,dl=None,ctx=None):
    P.days=ctx or (SRV if x>="2026-12-15" else OWN)                   # S12 started on the server on 15 Dec, with the server's previous days
    lib._md[x]=full[x] if dl is None else (shift(x,dl),)+tuple(full[x][1:])
    return [t for t in lib.run(x,[S],day_stop=1000) if t.strategy==S]
def row(t): return (f"{t.entry_time[11:19]} {t.strike:.0f}{t.option_type.value} {t.quantity:4d} {t.entry_price:7.2f} -> {t.exit_time[11:19]} {t.exit_price:7.2f} "
                    f"{t.exit_reason:20s} gross {t.realized_pnl:+10,.2f} net {t.net_pnl:+10,.2f}")
if __name__=="__main__":
    out={}
    for x in DAYS:
        T=out[x]=go(x); sn=full[x][0]
        print(f"{x} {dt.date.fromisoformat(x):%a} recorded {sn[0].ts[11:19]}-{sn[-1].ts[11:19]} ticks {'yes' if lib.load_ticks(x) else 'no '} | trades {len(T)} net {sum(t.net_pnl for t in T):+,.0f}")
        for t in T: print("    ",row(t)); print("        ",t.notes[0] if t.notes else "", "|", [n for n in t.notes if "average" in n][:1])
    A=[t for v in out.values() for t in v]; w=[t for t in A if t.net_pnl>0]; l=[t for t in A if t.net_pnl<=0]
    print("TOTAL",len(A),"trades net",round(sum(t.net_pnl for t in A)),"gross",round(sum(t.realized_pnl for t in A)),"won",len(w),"lost",len(l))
    pickle.dump(out,open(B+"/data/server/history/s12_recorded.pkl","wb"))
    print("\n30s check moved (robustness):")
    for dl in (None,5,10,15,20,25):
        z={x:go(x,dl) for x in DAYS if dl is None or lib.load_ticks(x)}
        print(dl,"total",round(sum(t.net_pnl for v in z.values() for t in v)),"trades",sum(len(v) for v in z.values()),"|"," ".join(f"{x[8:]}:{sum(t.net_pnl for t in v)/1000:+.1f}/{len(v)}" for x,v in z.items()))
    print("server's previous days for all:",{x[8:]:(len(v),round(sum(t.net_pnl for t in v))) for x in DAYS if x>="2026-12-08" for v in [go(x,None,SRV)]})
    print("own previous days for 15 Dec on:",{x[8:]:(len(v),round(sum(t.net_pnl for t in v))) for x in DAYS if x>="2026-12-15" for v in [go(x,None,OWN)]})
