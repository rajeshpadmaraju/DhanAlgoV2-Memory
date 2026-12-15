"""Which strategy for a normal day: all candidates on the 9 normal and 2+1 expiry days (10 lots, day stop 1,000/lot)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
N = "2026-12-15"; s, v = load_recording(lib.REC / f"snapshots-{N}.jsonl"); lib._md[N] = (s, candles_from_snapshots(s), v); lib.DAYS.append(N); lib.TICK_DAYS.append(N)
D = lib.DAYS; EX = EXPIRY | {N}; ND = [d for d in D if d not in EX]
IDS = ["S8_ADAPTIVE", "S15_HYBRID", "S16_HYBRID_GROWTH", "S17_STEADY_WALL", "S1_FADE_V3", "S1_FADE_V4", "S1_FADE_V2", "S10_CANDLE_BREAK", "S9_OI_SURGE", "S12_SNAP_BACK"]
print("normal days:", [d[8:] for d in ND], "| expiry:", sorted(d[8:] for d in EX))
for i in IDS:
    p = {d: [t for t in lib.run(d, [i], day_stop=1000) if t.strategy == i] for d in D}; n = [lib.net(p[d]) for d in ND]; ts = [t for d in ND for t in p[d]]
    print(f"{i:18s} normal {sum(n):+9,.0f} n {len(ts):2d} won {sum(t.net_pnl>0 for t in ts)/max(len(ts),1):4.0%} worst day {min(n):+8,.0f} worst trade {min(t.net_pnl for t in ts):+8,.0f} up/dn {sum(x>0 for x in n)}/{sum(x<0 for x in n)} without best day {sum(n)-max(n):+9,.0f} | {' '.join(f'{x/1000:+5.1f}' for x in n)} | 15 Dec {lib.net(p[N]):+8,.0f} | all {sum(lib.net(p[d]) for d in D):+9,.0f}")
