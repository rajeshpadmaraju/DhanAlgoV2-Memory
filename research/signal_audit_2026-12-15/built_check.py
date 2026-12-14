"""The audit as built in the backend, on the replayed days: does it give the research numbers? And the day-report section for 14 Dec."""
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
from app.modules.strategies import report
S8 = "S8_ADAPTIVE"
per = b.s8_days(0); rows = [t for d in D for t in per[d] if t.signal_audit]
print("S8 fades audited:", len(rows), "of", sum(1 for d in D for t in per[d] if "MOMO" not in t.signal_type))
for lab_, pick in (("0-2 warnings", lambda n: n < 3), ("3+ warnings", lambda n: n >= 3)):
    v = [t.net_pnl for t in rows if pick(t.signal_audit["count"])]; print(f"   {lab_}: {len(v)} trades, {sum(x > 0 for x in v)} won, {sum(v):+,.0f}")
for t in per["2026-12-14"][:3]: print("  ", t.entry_time[11:16], round(t.net_pnl), "|", [n for n in t.notes if n.startswith("Signal audit")][0])
allr = lib.run("2026-12-14", list(cfg.STRATEGY_REGISTRY), day_stop=1000)
print("\n".join(report.audit_lines(allr)))
