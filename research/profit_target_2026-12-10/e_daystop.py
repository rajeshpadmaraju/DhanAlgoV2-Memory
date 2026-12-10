"""
Step 5: the day stop at ONE amount on every strategy (1,000 per lot, the rule of 10 Dec), 8 days, 10 lots.
S7 got its own amount on 11 Dec (2,000); for this like-for-like table it is set to the same 1,000.
S7 at other sizes: f_s7_daystop.py.
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import *
cfg.S7_DAY_STOP_LOSS_PER_LOT = 1000.0      # like for like with the other rows (see the docstring)
print(f"{'strategy':16s} {'no stop':>9s} {'trades':>6s} {'worst day':>10s} | {'day stop':>9s} {'trades':>6s} {'worst day':>10s} | {'change':>9s} days better/worse")
for sid in ["S1_FADE", "S1_FADE_V2", "S1_FADE_V3", "S1_FADE_V4", "S1_FADE_V5", "S2_BREAKOUT", "S3_PCR_SCALP", "S4_OI_BUILDUP", "S6_IC_STRANGLE", "S7_EXPIRY_SCALP"]:
    a = all_days(sid, day_stop=0); b = all_days(sid, day_stop=1000)
    bt = sum(net(b[d]) > net(a[d]) + 1 for d in DAYS); wr = sum(net(b[d]) < net(a[d]) - 1 for d in DAYS)
    print(f"{sid:16s} {total(a):+9,.0f} {count(a):6d} {min(net(v) for v in a.values()):+10,.0f} | {total(b):+9,.0f} {count(b):6d} {min(net(v) for v in b.values()):+10,.0f} | {total(b)-total(a):+9,.0f} {bt}/{wr}")
    for d in DAYS:
        if abs(net(a[d]) - net(b[d])) > 1:
            print(f"      {d[5:]}: {net(a[d]):+9,.0f} ({len(a[d])} trades) -> {net(b[d]):+9,.0f} ({len(b[d])} trades)")
print("\nOther stop sizes on version 2 and version 4 (per lot):")
for sid in (V2, V4, V5):
    a = all_days(sid, day_stop=0)
    for ds in (500, 800, 1000, 1200, 1500, 2000):
        b = all_days(sid, day_stop=ds)
        print(f"   {sid[-2:]} stop {ds:5d}/lot: {total(b):+9,.0f} ({total(b)-total(a):+8,.0f}) worst day {min(net(v) for v in b.values()):+9,.0f} days better/worse {sum(net(b[d]) > net(a[d]) + 1 for d in DAYS)}/{sum(net(b[d]) < net(a[d]) - 1 for d in DAYS)}")
