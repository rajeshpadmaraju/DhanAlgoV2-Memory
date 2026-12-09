import sys, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from sim import TICK
def at(t, sec):
    h=t["hold"]; last=None
    for dt,px in t["path"]:
        if dt>=h+sec: return px
        last=px
    return last
def sig(t):
    return next(px for dt,px in t["path"] if dt>=t["hold"])
WC=[t for t in TICK if t["reason"]=="wall_collapse_exit"]
for name,grp in (("all 35 wall-collapse exits",WC),("losers at the signal (16)",[t for t in WC if t["exit"]<t["entry"]]),("winners at the signal (19)",[t for t in WC if t["exit"]>=t["entry"]])):
    print(name)
    for sec in (30,60,120,180,300,600,900):
        ch=[at(t,sec)/sig(t)-1 for t in grp]
        print(f"   +{sec//60}m{sec%60:02d}s: mean {statistics.mean(ch):+.2%} median {statistics.median(ch):+.2%}  higher than at signal: {sum(c>0 for c in ch)}/{len(ch)}")
    mx=[max(px for dt,px in t["path"] if t["hold"]<=dt<=t["hold"]+180)/sig(t)-1 for t in grp]
    mn=[min(px for dt,px in t["path"] if t["hold"]<=dt<=t["hold"]+180)/sig(t)-1 for t in grp]
    print(f"   within 3 min: best price median {statistics.median(mx):+.2%}, worst price median {statistics.median(mn):+.2%}")
L=[t for t in WC if t["exit"]<t["entry"]]
print("\nLosers by how far down at the signal -> bounced to entry+1% within 3 min?")
for lo,hi in ((0,.03),(.03,.06),(.06,1)):
    g=[t for t in L if lo<= 1-sig(t)/t["entry"] <hi]
    ok=sum(1 for t in g if max(px for dt,px in t["path"] if t["hold"]<=dt<=t["hold"]+180)>=t["entry"]*1.01+0.05)
    print(f"   {lo:.0%}-{hi:.0%} down at signal: {ok} of {len(g)} bounced")
