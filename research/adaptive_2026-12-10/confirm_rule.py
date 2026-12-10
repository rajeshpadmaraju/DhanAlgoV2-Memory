"""
The confirmation rule (11 Dec): a new regime must hold N snapshots before it replaces the old one.
How often does the label change per day, and what does S8 make, for N = 1 (no rule), 2, 4 (built), 6, 10?
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from s8_backtest import *
from app.modules.strategies.replay import load_recording

def flips(n):
    """Per day: changes of the confirmed regime, and of the picker's (playbook, side) decision, 09:45-15:00."""
    keep = cfg.CTX_CONFIRM_SNAPSHOTS; cfg.CTX_CONFIRM_SNAPSHOTS = n
    try:
        c = MarketContext(); out = {}
        for d in DAYS:
            snaps, _, _ = market(d); prev_r = prev_d = None; fr = fd = 0
            for s in snaps:
                r = c.observe(s, None)
                if not ("09:45" <= s.ts[11:16] < "15:00") or r.regime == "WARMUP": continue
                dec = s8.decide(r, False, 11 * 60); key = (dec.playbook is None, dec.sides)
                if prev_r is not None and r.regime != prev_r: fr += 1
                if prev_d is not None and key != prev_d: fd += 1
                prev_r, prev_d = r.regime, key
            out[d] = (fr, fd)
        return out
    finally:
        cfg.CTX_CONFIRM_SNAPSHOTS = keep

print("regime changes per day (confirmed label) / changes of 'trade or not, which side':")
print(f"{'N':>3s}  " + " ".join(f"{d[5:]:>9s}" for d in DAYS) + "    total")
for n in (1, 2, 4, 6, 10):
    f = flips(n)
    print(f"{n:3d}  " + " ".join(f"{f[d][0]:4d}/{f[d][1]:<4d}" for d in DAYS) + f"   {sum(v[0] for v in f.values()):4d}/{sum(v[1] for v in f.values())}")
print("\nS8 result, 8 days, 10 lots, day stop on:")
for n in (1, 2, 4, 6, 10):
    row(f"confirm {n} snapshot(s) ({n*30//60} min {n*30%60:02d} s)" + ("  <- built" if n == 4 else "  <- before the rule" if n == 1 else ""), s8_days(1000, CTX_CONFIRM_SNAPSHOTS=n))
print("\n10 Dec with the rule as built: trades and what the picker did")
ts = [t for t in run("2026-12-10", ["S8_ADAPTIVE"], day_stop=1000) if t.strategy == "S8_ADAPTIVE"]
for t in ts:
    print("  ", fmt(t)); [print("      ", n) for n in t.notes if n.startswith("Context")]
for s in LAST["signals"]:
    print("  ", s.timestamp[11:16], s.state, s.signal_type, s.reason[:140])
