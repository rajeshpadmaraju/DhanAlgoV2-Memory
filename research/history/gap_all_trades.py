import sys; R="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research"; sys.path[:0]=[R+"/history",R+"/new_strategies_2026-12-15"]
from hist import *; import statistics as st
from base import lib, load_recording, candles_from_snapshots as cfs
N="2026-12-15"; s,v=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s,cfs(s),v); lib.DAYS.append(N); lib.TICK_DAYS.append(N)
D=["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]
IDS=["S8_ADAPTIVE","S15_HYBRID","S16_HYBRID_GROWTH","S17_STEADY_WALL","S1_FADE","S1_FADE_V2","S1_FADE_V3","S1_FADE_V4","S1_FADE_V5","S7_EXPIRY_SCALP","S9_OI_SURGE","S10_CANDLE_BREAK","S11_TWO_HOUR_TREND","S12_SNAP_BACK","S13_WRITER_FLOW","S14_SURGE_FLOW"]
h={x:run(x,IDS) for x in D}; o={x:lib.run(x,IDS,day_stop=1000) for x in D}
for i in IDS:
    g=lambda z:[sum(t.net_pnl for t in z[x] if t.strategy==i) for x in D]; n=lambda z:sum(t.strategy==i for x in D for t in z[x])
    a,b=g(h),g(o); df=[q-p for p,q in zip(a,b)]
    print(f"{i:20s} hist {sum(a):+9.0f}/{n(h)} = {sum(a)/max(n(h),1):+6.0f} rec {sum(b):+9.0f}/{n(o)} = {sum(b)/max(n(o),1):+6.0f} | gap/trade {sum(b)/max(n(o),1)-sum(a)/max(n(h),1):+6.0f} | day gap mean {st.mean(df):+.0f} se {st.stdev(df)/3:.0f}")
