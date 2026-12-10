"""
Expiry scalp (S7) with its day stop at different sizes. User, 11 Dec: "for expiries keep 2000 per lot ... test it".
Full engine replay of the two recorded expiry days (1 Dec: recording starts 10:41; 8 Dec: full day), 10 lots.
S7 judges its exits on the 30s snapshots, so ticks do not change it.
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import *
S7 = "S7_EXPIRY_SCALP"
EXPIRY_DAYS = ["2026-12-01", "2026-12-08"]

def s7(per_lot):
    """{day: trades} with S7's own day stop at `per_lot` (0 = none). The common stop stays at 1,000."""
    keep = cfg.S7_DAY_STOP_LOSS_PER_LOT; cfg.S7_DAY_STOP_LOSS_PER_LOT = per_lot
    try: return {d: [t for t in run(d, [S7], day_stop=1000) if t.strategy == S7] for d in EXPIRY_DAYS}
    finally: cfg.S7_DAY_STOP_LOSS_PER_LOT = keep

free = s7(0)
print("S7 with NO day stop, every trade (10 lots):")
for d in EXPIRY_DAYS:
    cum = 0
    for t in free[d]:
        cum += t.net_pnl
        print(f"   {d[5:]} {t.signal_type:13s} {fmt(t)}  per lot {t.net_pnl/t.lots:+7,.0f} | day so far {cum:+8,.0f} ({cum/t.lots:+6,.0f} per lot)")
print(f"\n{'day stop per lot':>18s} {'stop at 10 lots':>16s} | {'1 Dec':>9s} {'trades':>6s} | {'8 Dec':>9s} {'trades':>6s} | {'total':>9s} {'vs no stop':>10s}")
base = sum(net(v) for v in free.values())
for per_lot in (500, 750, 1000, 1010, 1100, 1250, 1500, 2000, 2500, 3000, 0):
    r = free if per_lot == 0 else s7(per_lot)
    tot = sum(net(v) for v in r.values())
    print(f"{('none' if per_lot == 0 else f'{per_lot:,}'):>18s} {('-' if per_lot == 0 else f'{per_lot*10:,}'):>16s} | {net(r[EXPIRY_DAYS[0]]):+9,.0f} {len(r[EXPIRY_DAYS[0]]):6d} | {net(r[EXPIRY_DAYS[1]]):+9,.0f} {len(r[EXPIRY_DAYS[1]]):6d} | {tot:+9,.0f} {tot-base:+10,.0f}")
print("\nAs built now (S7 2,000 per lot, every other strategy 1,000):")
built = {d: [t for t in run(d, [S7], day_stop=1000) if t.strategy == S7] for d in EXPIRY_DAYS}
print("   " + " | ".join(f"{d[5:]} {net(built[d]):+,.0f} ({len(built[d])} trades)" for d in EXPIRY_DAYS) + f" | total {sum(net(v) for v in built.values()):+,.0f}")
print("   S7 on the 6 non-expiry days:", sum(len([t for t in run(d, [S7], day_stop=1000)]) for d in DAYS if d not in EXPIRY_DAYS), "trades")
