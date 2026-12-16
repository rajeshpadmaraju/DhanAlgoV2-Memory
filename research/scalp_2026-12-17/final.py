"""ONE look at 2025-2026 for the two versions fixed from 2022-2024 (chosen 17 Dec 2026 01:45, from 16 signals x 9 exits x 6 markets, so luck is likely):
 A expiry day until 12:30, NIFTY within 0.1 usual range of its VWAP: buy against a 15-minute high/low (CE at the low, PE at the high), 10% stop, no target, out after 30 min.
 B expiry day until 12:30, with the day's direction (VWAP and open), puts/calls freshly written that way (15 min), after a small pullback: 10% stop, 10% target, 20 min.
For information: every signal with the 1:2 scalp 5%/10% on all days."""
from rules import *
S0=dict(RULES); m=(F["dte"]==0)&(t<195)
for lab,n,j in (("A fade 15-min extreme",'fade 15m extreme, flat day',7),("B trend + OI + pullback","trend + OI + pullback",5)):
    s=np.where(m,S0[n],0)
    for ys in ((2022,2023,2024),(2025,2026)):
        T=trades(s,j,ys); p=np.array([a for _,a in T]); print(f"{lab} {SETS[j]} {ys}: n {len(p)} won {np.mean(p>0):.0%} avg {p.mean():+.0f} total {p.sum():+,.0f} t {p.mean()/p.std()*len(p)**.5:+.1f} | "+" ".join(f"{y}: {sum(a for x,a in T if x//10000==y):+,.0f}" for y in ys))
print("\nthe 1:2 scalp (5% stop, 10% target, 15 min) on 2025-2026, all days"); show((2025,2026),sets=[2])
