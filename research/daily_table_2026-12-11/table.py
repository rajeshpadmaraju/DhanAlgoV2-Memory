"""Every strategy, every recorded day, current rules (10 lots, day stop 1,000/lot; S7 2,000/lot). Tick-level replay, S8 context primed."""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/adaptive_2026-12-10"); sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/profit_target_2026-12-10")
from s8_backtest import *   # patches lib._run to prime the market context
IDS = list(cfg.STRATEGY_REGISTRY)
res = {d: run(d, IDS, day_stop=1000) for d in DAYS}
print("limits:", {s: (cfg.lots_for(cfg.params_for(s)), cfg.day_stop_per_lot(s), cfg.day_stop_loss(s)) for s in IDS})
for s in IDS:
    row = []
    for d in DAYS:
        ts = [t for t in res[d] if t.strategy == s]
        stopped = cfg.day_stop_loss(s) > 0 and min([0] + [sum(x.net_pnl for x in ts[:i+1]) for i in range(len(ts))]) <= -cfg.day_stop_loss(s)
        row.append(f"{d[5:]}:{sum(t.net_pnl for t in ts):+.0f}/{len(ts)}/{sum(t.net_pnl>0 for t in ts)}{'/STOP' if stopped else ''}")
    print(s, " ".join(row))
