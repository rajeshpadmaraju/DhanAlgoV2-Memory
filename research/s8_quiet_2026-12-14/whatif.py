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

# What-if: one change at a time, on 14 Dec alone and on all recorded days (10 lots, day stop 1,000/lot)
import bisect
from datetime import datetime
s8=b.s8; T="2026-12-14"
O=dict(take=s8._take_fade,block=s8.fade_block,ser=s8.structural_exit_reason,dec=s8.decide)
def reset(): s8._take_fade,s8.fade_block,s8.structural_exit_reason,s8.decide=O["take"],O["block"],O["ser"],O["dec"]
def stop(p,only_quiet=False):
    async def f(engine,snap,now,reading,decision,st,*a,**k):
        n=len(engine.open_trades); await O["take"](engine,snap,now,reading,decision,st,*a,**k)
        if len(engine.open_trades)>n and (not only_quiet or "QUIET" in st):
            t=engine.open_trades[-1]; t.sl_premium=t.trailing_stop_price=round(t.entry_price*(1-p),2)
    s8._take_fade=f
def target(p):
    async def f(engine,snap,now,reading,decision,st,*a,**k):
        await O["take"](engine,snap,now,reading,decision,st,*a,**k)
    s8._take_fade=f
def oi_gate(minutes,quiet_only):
    async def f(engine,snap,now,reading,decision,st,wall,ot,oim,wis):
        ser=engine._oi_series(wall,"PE" if ot.value=="CE" else "CE"); n=minutes*2
        if (not quiet_only or "QUIET" in st) and len(ser)>n and ser[-1]<=ser[-1-n]: return
        await O["take"](engine,snap,now,reading,decision,st,wall,ot,oim,wis)
    s8._take_fade=f
def lean(limit):
    def f(r,d,ot):
        sc=r.score if ot.value=="CE" else -r.score
        return "score against" if sc<=-limit else O["block"](r,d,ot)
    s8.fade_block=f
def brk(points,quiet_only=True):
    def f(engine,t):
        sp=engine.history[-1].spot; ce=t.option_type.value=="CE"
        if (s8.is_quiet(t) or not quiet_only) and ((ce and sp<t.wall_strike-points) or (not ce and sp>t.wall_strike+points)): return "wall_collapse_exit"
        return O["ser"](engine,t)
    s8.structural_exit_reason=f
def tstop(m,quiet_only=True):
    def f(engine,t):
        h=engine.history[-1]; held=(datetime.fromisoformat(h.ts)-datetime.fromisoformat(t.entry_time)).total_seconds()/60
        if (s8.is_quiet(t) or not quiet_only) and held>=m and t.current_price<t.entry_price: return "wall_collapse_exit"
        return O["ser"](engine,t)
    s8.structural_exit_reason=f
def noq():
    def f(*a):
        r=O["dec"](*a); return s8.Decision(None,"NONE","x") if r.playbook=="QUIET" else r
    s8.decide=f
def show(v): return " ".join(f"{t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {t.net_pnl:+.0f};" for t in v)
V=[("as built",None,{}),
 *[(f"stop {p:.0%} all fades",(lambda p=p:stop(p)),{}) for p in (.05,.08,.10,.12,.15,.20)],
 *[(f"stop {p:.0%} quiet only",(lambda p=p:stop(p,True)),{}) for p in (.05,.08,.10,.12,.15)],
 *[(f"quiet target {p:.1%}",None,dict(S8_QUIET_TARGET_PCT=p)) for p in (.03,.07,.10,.15)],
 ("growing support (oim>=1)",None,dict(S8_OIM_BUILD_THRESHOLD=1)),
 *[(f"support OI up over {m} min, {'quiet' if q else 'all'}",(lambda m=m,q=q:oi_gate(m,q)),{}) for m in (2,5,10) for q in (True,False)],
 *[(f"skip when score {l}+ against",(lambda l=l:lean(l)),{}) for l in (1,2)],
 *[(f"exit when wall broken by {x} pts, quiet",(lambda x=x:brk(x)),{}) for x in (0,10)],
 ("exit when wall broken by 0 pts, all",lambda:brk(0,False),{}),
 *[(f"exit if losing after {m} min, quiet",(lambda m=m:tstop(m)),{}) for m in (2,3,5)],
 *[(f"against limit {u} units",None,dict(S8_AGAINST_UNITS=u)) for u in (.2,.35)],
 *[(f"dead below {u} units",None,dict(CTX_DEAD_RANGE_UNITS=u)) for u in (1.1,1.2)],
 ("wall at least 40 pts away",None,dict(S8_MIN_WALL_DISTANCE=40)),
 ("no quiet",noq,{}),
 ("no quiet + stop 10%",lambda:(noq(),stop(.10)),{}),
]
print("snapshots 14 Dec",len(lib.market(T)[0]),lib.market(T)[0][-1].ts)
print(f"{'change':42} {'14Dec':>8} {'10 days':>9} {'other9':>9} n  up/down worst")
for lab,fn,kw in V:
    reset(); fn and fn(); per=b.s8_days(1000,**kw); reset()
    tot=lib.total(per); td=lib.net(per[T])
    print(f"{lab:42} {td:+8.0f} {tot:+9.0f} {tot-td:+9.0f} {lib.count(per):3} {sum(lib.net(v)>0 for v in per.values())}/{sum(lib.net(v)<0 for v in per.values())} {min(lib.net(v) for v in per.values()):+8.0f} | {show(per[T])}")
print("\nlive trades tick by tick: option price after entry")
tk=lib.load_ticks(T); pts=lib.market(T)[0]
for ent,ex,K,px in (("10:37:06","10:44:44",25950.0,96.30),("11:38:02","11:38:30",25900.0,95.11),("11:54:47","12:05:28",25900.0,89.49)):
    sid=next(p.ce_sid for s in pts[-1:] for k,p in s.points.items() if k==K)
    a,e=[datetime.fromisoformat(f"{T}T{x}+05:30").timestamp() for x in (ent,ex)]
    ts,p=tk[str(sid)]; i,j=bisect.bisect_left(ts,a),bisect.bisect_right(ts,e)
    seg=list(zip(ts[i:j],p[i:j])); hi=max(seg,key=lambda x:x[1]); lo=min(seg,key=lambda x:x[1])
    k=bisect.bisect_right(ts,e+1800); aft=list(zip(ts[j:k],p[j:k])); ha=max(aft,key=lambda x:x[1]); la=min(aft,key=lambda x:x[1])
    f=lambda x:datetime.fromtimestamp(x[0]).strftime("%H:%M:%S")+f" {x[1]:.2f} ({x[1]/px-1:+.1%})"
    print(ent,K,"best while held",f(hi),"| worst",f(lo),"| next 30 min best",f(ha),"worst",f(la))
