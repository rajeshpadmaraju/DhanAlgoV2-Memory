"""Every judgement of one strategy on one day, as built, beside the search's numbers at the same candles.  python why.py AV4 2026-02-09"""
import os, sys
import numpy as np
os.environ["FINDER_2026"] = os.environ["R_UNLOCK_2026"] = "1"
import history as Hh
from history import avwap, cfg, D
sys.path.insert(0, os.path.join(os.path.dirname(Hh.HERE), "strategy_finder"))
import finder as F  # noqa: E402
from ideas import avwap as AV  # noqa: E402

code, day = sys.argv[1], sys.argv[2]
sid = next(s for s in cfg.AV_STRATEGY_IDS if s.startswith(code + "_"))
rule = cfg.AV_RULES[sid]
Hh.setup()
log, real = [], avwap.judge


def judge(st, r, end, engine, snap):
    out = real(st, r, end, engine, snap)
    f = avwap.filters(st, r, end, engine, snap)
    log.append((end, out, f))
    return out


avwap.judge = judge
x, r = Hh.run_day((day, (sid,), sid in cfg.AV_SELL_IDS))
P = F.load(*(F.FIND if day < "2026" else F.CHECK), AV)
i = P.days.index(day)
for end, (side, why), f in log:
    t = end
    print(f"{avwap.clock(555 + end + 1)} side {side:+d} | built: trend {f['trend']} adx {f['adx'] and round(f['adx'], 1)} skew {f['skew'] and round(f['skew'], 2)} | "
          f"search: trend {P.trend[i, t]:+.0f} adx {P.adx[i, t]:.1f} skew {P.skew[i, t]:.2f} | {why}")
print([(q["entry"], q["typ"], round(q["net"])) for q in r["trades"]])
