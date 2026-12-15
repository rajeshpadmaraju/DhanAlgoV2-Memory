"""All strategies as built, on every day of 2025-2026. Saves every trade to data/server/history/retest.pkl."""
import sys; sys.path.insert(0, __file__.rsplit("/",1)[0])
from hist import *; from concurrent.futures import ProcessPoolExecutor
IDS=["S8_ADAPTIVE","S15_HYBRID","S16_HYBRID_GROWTH","S17_STEADY_WALL","S1_FADE","S1_FADE_V2","S1_FADE_V3","S1_FADE_V4","S1_FADE_V5","S2_BREAKOUT","S3_PCR_SCALP","S4_OI_BUILDUP","S7_EXPIRY_SCALP","S9_OI_SURGE","S10_CANDLE_BREAK","S11_TWO_HOUR_TREND","S12_SNAP_BACK","S13_WRITER_FLOW","S14_SURGE_FLOW"]
def one(x):
    sp=[s.spot for s in load(x)[0]]
    return x,[dict(s=t.strategy,sig=t.signal_type,e=t.entry_time,x=t.exit_time,ot=t.option_type.value,k=t.strike,lots=t.lots,ep=t.entry_price,xp=t.exit_price,why=t.exit_reason,net=t.net_pnl,gross=t.gross_pnl) for t in run(x,IDS)],(sp[0],max(sp),min(sp),sp[-1])
if __name__=="__main__":
    import time; t0=time.time(); context_days()
    with ProcessPoolExecutor(8) as p: r=list(p.map(one,DAYS,chunksize=4))
    pickle.dump({x:(t,m) for x,t,m in r},open(CACHE+"/../retest.pkl","wb")); print(len(r),"days",round(time.time()-t0),"s")
