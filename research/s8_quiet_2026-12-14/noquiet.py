import sys
R="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/"
sys.path[:0]=[R+"adaptive_2026-12-10",R+"profit_target_2026-12-10"]
import lib
from pathlib import Path
from app.modules.strategies.replay import load_recording,candles_from_snapshots
lib.REC=Path(sys.argv[1]); lib.DAYS+=["2026-12-11","2026-12-14"]; lib.TICK_DAYS+=["2026-12-11","2026-12-14"]
for d in ("2026-12-11","2026-12-14"):
    s,v=load_recording(lib.REC/f"snapshots-{d}.jsonl"); lib._md[d]=(s,candles_from_snapshots(s),v)
# load_ticks tolerates a truncated gz
import gzip
_o=lib.load_ticks
def lt(day):
    if day!="2026-12-14": return _o(day)
    if day not in lib._ticks:
        out={}
        try:
            with gzip.open(lib.REC/f"ticks-{day}.csv.gz","rt") as fh:
                for line in fh:
                    p=line.split(",")
                    try: ts=int(p[0])/1000;px=float(p[2])
                    except: continue
                    a=out.setdefault(p[1],([],[]));a[0].append(ts);a[1].append(px)
        except EOFError: pass
        lib._ticks[day]=out
    return lib._ticks[day]
lib.load_ticks=lt
import s8_backtest as b; b.load_ticks=lt
cfg=lib.cfg; D=lib.DAYS
def feat(d,t):
    sn=[s for s in lib.market(d)[0] if s.ts<=t.entry_time][-21:]
    side="ce_oi" if t.option_type.value=="PE" else "pe_oi"
    ser=[getattr(s.points[t.wall_strike],side) for s in sn if t.wall_strike in s.points]
    l=ser[-5:]; o=sum((y>x)-(y<x) for x,y in zip(l,l[1:]))
    return o,l[-1]-l[0],(ser[-1]/ser[0]-1)*100
def table(sid,ds):
    per=b.s8_days(ds) if sid=="S8_ADAPTIVE" else lib.all_days(sid,day_stop=ds)
    g={}
    print("\n==",sid,"day stop",ds)
    for d in D:
        for t in per[d]:
            if "MOMO" in t.signal_type: continue
            o,c,c10=feat(d,t)
            if sid=="S8_ADAPTIVE": print(d[5:],t.entry_time[11:16],t.signal_type,f"{t.strike:.0f}{t.option_type.value}",f"wall {t.wall_strike:.0f}",f"oim {o:+d} d2m {c:+d} d10m {c10:+.1f}%",t.exit_reason,round(t.net_pnl))
            for k in (("oim0" if o==0 else "oim+"),("10m up" if c10>0 else "10m down"),("QUIET" if "QUIET" in t.signal_type else "fade"), ("QUIET " if "QUIET" in t.signal_type else "fade ")+("oim0" if o==0 else "oim+")):
                g.setdefault(k,[]).append(t.net_pnl)
    for k,v in sorted(g.items()):
        w=[x for x in v if x>0];l=[x for x in v if x<=0]
        print(f"  {k:12} n={len(v)} win={len(w)} net={sum(v):+.0f} avgwin={sum(w)/max(len(w),1):+.0f} avgloss={sum(l)/max(len(l),1):+.0f}")

o=b.s8.decide
def dec(*a):
    r=o(*a); return b.s8.Decision(None,"NONE","quiet skipped") if r.playbook=="QUIET" else r
print("last 14 Dec snapshot",lib.market("2026-12-14")[0][-1].ts)
for ds in (1000,0):
    base=b.s8_days(ds); b.s8.decide=dec; nq=b.s8_days(ds); b.s8.decide=o
    print("\n#### day stop",ds); b.row("as built",base); b.row("no quiet",nq)
    old={(t.entry_time[:16],t.strike,t.option_type) for v in base.values() for t in v}
    for d in D:
        print(d[5:],"as built",len(base[d]),round(lib.net(base[d])),"| no quiet",len(nq[d]),round(lib.net(nq[d])))
        for t in nq[d]:
            print("   ",t.entry_time[11:16],t.exit_time[11:16],t.signal_type,f"{t.strike:.0f}{t.option_type.value}",t.lots,f"{t.entry_price:.2f}->{t.exit_price:.2f}",t.exit_reason,round(t.net_pnl),"" if (t.entry_time[:16],t.strike,t.option_type) in old else "NEW")
    for k in ("MOMO","FADE"):
        v=[t.net_pnl for x in nq.values() for t in x if k in t.signal_type]; w=[x for x in v if x>0]; l=[x for x in v if x<=0]
        print(k,len(v),"won",len(w),round(sum(v)),"avg win",round(sum(w)/max(len(w),1)),"avg loss",round(sum(l)/max(len(l),1)),"max loss",round(min(v)))
