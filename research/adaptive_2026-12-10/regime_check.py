"""
Does the context reading say anything about what NIFTY does next?
For every snapshot of every recorded day (days fed in order, so previous-day levels are real):
the regime, and NIFTY's move over the next 15/30/60 minutes. Also the spread of each input.
"""
import sys, bisect, statistics, logging
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2"); logging.basicConfig(level=logging.ERROR)
from datetime import datetime
from pathlib import Path
from app.modules.strategies import config as cfg
from app.modules.strategies.context import MarketContext
from app.modules.strategies.replay import load_recording
REC = Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data/recordings")
DAYS = ["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10"]
def readings():
    # This study describes the scorecard itself: every snapshot's own reading. The confirmation rule
    # of 11 Dec (a new regime must hold 2 minutes) is switched off here so the saved results reproduce.
    cfg.CTX_CONFIRM_SNAPSHOTS = 1
    ctx = MarketContext(); out = {}
    for d in DAYS:
        snaps, vix = load_recording(REC / f"snapshots-{d}.jsonl"); v = dict(vix)
        out[d] = [(datetime.fromisoformat(s.ts).timestamp(), ctx.observe(s, v.get(s.epoch))) for s in snaps]
    return out, ctx
if __name__ == "__main__":
    R, ctx = readings()
    print("day summaries:", {d[5:]: (round(s.open), round(s.high), round(s.low), round(s.close), f"{s.hours:.1f}h") for d, s in ctx.days.items()})
    print("unit (yardstick, points) used per day:", {d[5:]: round(ctx.unit(d), 1) for d in DAYS})
    print("each day's own 30-min range quartile / median:", {d[5:]: (s.range30_q1, s.range30_median) for d, s in ctx.days.items()})
    allr = [r for d in DAYS for _, r in R[d] if r.regime != "WARMUP"]
    for name in ("oi_flow30", "pcr_chg30", "move30", "move60", "range30", "efficiency30", "straddle_chg30"):
        xs = sorted(abs(getattr(r, name)) for r in allr)
        print(f"  |{name}| percentiles 25/50/75/90: " + " / ".join(f"{xs[int(len(xs)*q)]:.3f}" for q in (0.25, 0.5, 0.75, 0.9)))
    print("\nshare of time per regime, per day:")
    for d in DAYS:
        rs = [r.regime for _, r in R[d]]; n = len(rs)
        print(f"  {d[5:]} " + " ".join(f"{k}:{rs.count(k)/n:4.0%}" for k in ("TREND_UP", "TREND_DOWN", "RANGE", "DEAD", "WARMUP")))
    print("\nNIFTY's move AFTER a reading (points; for TREND_DOWN the sign is flipped, so + = the regime was right):")
    for h in (15, 30, 60):
        print(f"  next {h} min:")
        for reg in ("TREND_UP", "TREND_DOWN", "RANGE", "DEAD"):
            fw = []; perday = {}
            for d in DAYS:
                ts = [t for t, _ in R[d]]; sp = [r.spot for _, r in R[d]]
                for i, (t, r) in enumerate(R[d]):
                    if r.regime != reg or r.ts[11:16] < "10:00" or r.ts[11:16] > "14:15": continue
                    j = bisect.bisect_left(ts, t + h * 60)
                    if j >= len(ts): continue
                    mv = sp[j] - sp[i]
                    if reg == "TREND_DOWN": mv = -mv
                    fw.append(mv); perday.setdefault(d[5:], []).append(mv)
            if fw:
                print(f"    {reg:10s} n={len(fw):4d} mean {statistics.mean(fw):+6.1f} median {statistics.median(fw):+6.1f} right {sum(x>0 for x in fw)/len(fw):4.0%} | per day mean: "
                      + " ".join(f"{k}:{statistics.mean(v):+5.0f}({len(v)})" for k, v in perday.items()))
    print("\ntimeline (every 15 min):")
    for d in DAYS[2:]:
        line = []; nxt = "10:00"
        for t, r in R[d]:
            hm = r.ts[11:16]
            if hm >= nxt:
                line.append(f"{hm} {{'TREND_UP':'UP','TREND_DOWN':'DN','RANGE':'rg','DEAD':'--','WARMUP':'..'}}".format() if False else f"{hm}:{ {'TREND_UP':'UP','TREND_DOWN':'DN','RANGE':'rg','DEAD':'--','WARMUP':'..'}[r.regime]}{r.score:+d}")
                m = int(hm[:2]) * 60 + int(hm[3:]) + 15; nxt = f"{m//60:02d}:{m%60:02d}"
        print(f"  {d[5:]} " + " ".join(line))
