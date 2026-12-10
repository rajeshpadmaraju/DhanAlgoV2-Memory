"""Step 1: version 2 as it is, and version 5 with the 4.9% limit, every recorded day (10 lots)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import *
import collections
print("tick days:", [d[8:] for d in TICK_DAYS])
for label, kw in (("NO day stop", dict(day_stop=0)), ("WITH day stop 1,000/lot", dict(day_stop=1000))):
    v2 = all_days(V2, **kw); v5 = all_days(V5, **kw)
    print(f"\n===== {label} =====")
    print(f"{'day':6s} {'V2 trades':>9s} {'V2 net':>9s} | {'V5 trades':>9s} {'V5 net':>9s} {'diff':>9s}   V5 exits")
    for d in DAYS:
        ex = collections.Counter(t.exit_reason for t in v5[d])
        print(f"{d[5:]:6s} {len(v2[d]):9d} {net(v2[d]):+9,.0f} | {len(v5[d]):9d} {net(v5[d]):+9,.0f} {net(v5[d])-net(v2[d]):+9,.0f}   {dict(ex)}")
    print(f"{'TOTAL':6s} {count(v2):9d} {total(v2):+9,.0f} | {count(v5):9d} {total(v5):+9,.0f} {total(v5)-total(v2):+9,.0f}")
    for name, pd in (("V2", v2), ("V5", v5)):
        ts = [t for d in DAYS for t in pd[d]]
        w = [t.net_pnl for t in ts if t.net_pnl > 0]; l = [t.net_pnl for t in ts if t.net_pnl <= 0]
        print(f"  {name}: win rate {len(w)/len(ts):.0%}, avg win {sum(w)/max(len(w),1):+,.0f}, avg loss {sum(l)/max(len(l),1):+,.0f}, "
              f"worst day {min(net(v) for v in pd.values()):+,.0f}, best day {max(net(v) for v in pd.values()):+,.0f}, "
              f"days up/down {sum(net(v)>0 for v in pd.values())}/{sum(net(v)<0 for v in pd.values())}")
    if kw["day_stop"] == 0:
        for d in DAYS:
            print(f"\n  {d}"); 
            for name, pd in (("V2", v2), ("V5", v5)):
                for t in pd[d]: print(f"    {name} {fmt(t)}")
