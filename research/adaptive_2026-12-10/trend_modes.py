"""Strategy 8: what do the three choices for a one-way market (stand aside / only with it / ignore it) actually trade?"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from s8_backtest import *
runs = {m: s8_days(1000, S8_TREND_MODE=m) for m in ("aside", "with", "both")}
key = lambda t: (t.entry_time, t.signal_type)
for a, b in (("aside", "with"), ("with", "both")):
    A = {key(t): t for d in DAYS for t in runs[a][d]}; B = {key(t): t for d in DAYS for t in runs[b][d]}
    only_b = [B[k] for k in sorted(B) if k not in A]; only_a = [A[k] for k in sorted(A) if k not in B]
    print(f"\n'{b}' ({total(runs[b]):+,.0f}) compared with '{a}' ({total(runs[a]):+,.0f}):")
    print(f"  trades only in '{b}': {len(only_b)}, net {sum(t.net_pnl for t in only_b):+,.0f}")
    for t in only_b:
        note = next((n for n in t.notes if n.startswith("Context:")), "")
        print(f"     {t.entry_time[5:10]} {t.signal_type:11s} {fmt(t)} | {note[9:75]}")
    print(f"  trades only in '{a}' (displaced): {len(only_a)}, net {sum(t.net_pnl for t in only_a):+,.0f}")
    for t in only_a: print(f"     {t.entry_time[5:10]} {t.signal_type:11s} {fmt(t)}")
print("\nTrend-regime trades in 'both', by side relative to the trend:")
w = c = 0; nw = nc = 0
for d in DAYS:
    for t in runs["both"][d]:
        note = next((n for n in t.notes if n.startswith("Context:")), "")
        if "TREND_UP" in note or "TREND_DOWN" in note:
            up = "TREND_UP" in note; withit = (t.option_type.value == "CE") == up
            if withit: w += t.net_pnl; nw += 1
            else: c += t.net_pnl; nc += 1
print(f"   with the trend: {nw} trades {w:+,.0f} | against the trend: {nc} trades {c:+,.0f}")
