"""Tick-level engine replay: V2 vs V3 with change 1 only vs V3 with changes 1+2 (10 lots)."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import tick_replay as tr
from app.modules.strategies import config as cfg
days = ["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09"]
T = {"v2": 0, "c1": 0, "c12": 0}; why = {}
for d in days:
    cfg.S1V3_PROFIT_WAIT_SEC = 180
    both = asyncio.run(tr.run(d, ["S1_FADE_V2", "S1_FADE_V3"]))
    v2 = [t for t in both if t.strategy == "S1_FADE_V2"]; c12 = [t for t in both if t.strategy == "S1_FADE_V3"]
    cfg.S1V3_PROFIT_WAIT_SEC = 0
    c1 = [t for t in asyncio.run(tr.run(d, ["S1_FADE_V3"])) if t.strategy == "S1_FADE_V3"]
    cfg.S1V3_PROFIT_WAIT_SEC = 180
    n = {k: sum(t.net_pnl for t in x) for k, x in (("v2", v2), ("c1", c1), ("c12", c12))}
    for k in T: T[k] += n[k]
    same = [t.entry_time for t in v2] == [t.entry_time for t in c12]
    for t in c12:
        if t.exit_reason.startswith(("profit_", "bounce_")):
            w = why.setdefault(t.exit_reason, [0, 0.0]); a = next(x for x in v2 if x.entry_time == t.entry_time)
            w[0] += 1; w[1] += t.net_pnl - a.net_pnl
    print(f"{d}: V2 {n['v2']:+9,.0f} | V3 change 1 only {n['c1']:+9,.0f} ({n['c1']-n['v2']:+7,.0f}) | V3 changes 1+2 {n['c12']:+9,.0f} ({n['c12']-n['v2']:+7,.0f}) | same entries as V2: {same}")
    if d == days[-1]:
        for t in c12: print("     ", tr.fmt(t))
print(f"TOTAL V2 {T['v2']:+,.0f} | change 1 only {T['c1']:+,.0f} ({T['c1']-T['v2']:+,.0f}) | changes 1+2 {T['c12']:+,.0f} ({T['c12']-T['v2']:+,.0f})")
print("By exit reason (count, total change vs V2's exit of the same trade):", {k: (v[0], round(v[1])) for k, v in why.items()})
