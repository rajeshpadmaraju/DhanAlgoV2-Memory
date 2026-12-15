"""What would reacting earlier have been worth? Option price N seconds before/after the bot's own entry and wall-collapse exit (recorded ticks)."""
import sys, bisect, statistics as st; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
from datetime import datetime
N="2026-12-15"; s,v=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s,candles_from_snapshots(s),v); lib.DAYS.append(N); lib.TICK_DAYS.append(N)
ep=lambda x: datetime.fromisoformat(x).timestamp()
def px(d,sid,t):
    ts,p=lib.load_ticks(d).get(str(sid),([],[])); i=bisect.bisect_right(ts,t)-1
    return p[i] if i>=0 and t-ts[i]<15 else None
for sid in ("S8_ADAPTIVE","S17_STEADY_WALL","S1_FADE_V2"):
    T=[(d,t) for d in lib.TICK_DAYS for t in lib.run(d,[sid],day_stop=1000) if t.strategy==sid]
    print(f"\n{sid}: {len(T)} trades on days with ticks (per trade at 10 lots = 650 units)")
    for name,key,sel,sg in (("fade entry",lambda t:t.entry_time,lambda t:"MOMO" not in t.signal_type,1),("momentum entry",lambda t:t.entry_time,lambda t:"MOMO" in t.signal_type,1),("wall-collapse exit",lambda t:t.exit_signal_time or t.exit_time,lambda t:(t.exit_reason or "").startswith(("wall_collapse","bounce","profit_l","profit_s","profit_ti")),-1)):
        o=[]
        for dt_ in (-25,-15,-10,-5,5,15):
            z=[]
            for d,t in T:
                if not sel(t): continue
                a,b_=px(d,t.security_id,ep(key(t))+1.5),px(d,t.security_id,ep(key(t))+1.5+dt_)
                if a and b_: z.append((a-b_)*sg)   # + = acting at that moment was better
            if z: o.append(f"{dt_:+d}s {st.mean(z)*650:+6.0f} (better {sum(x>0 for x in z)}/{len(z)})")
        print(f"  {name:19s}", " | ".join(o))
