"""Why did S8 lose 19,120 on 9 Dec? The four trades, and the last one minute by minute."""
import sys; sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/adaptive_2026-12-10")
from s8_backtest import *
from app.modules.strategies import indicators as ind
D = "2026-12-09"
ts = [t for t in run(D, ["S8_ADAPTIVE"], day_stop=1000) if t.strategy == "S8_ADAPTIVE"]
cum = 0
print("S8 on 9 Dec (10 lots):")
for t in ts:
    cum += t.net_pnl
    print(f"  {t.signal_type:11s} {fmt(t)} | day so far {cum:+8,.0f} | wall {t.wall_strike:.0f} spot stop {t.sl_spot:.0f} premium stop {t.sl_premium} target {t.target1}")
bad = ts[-1]
print("\nthe last trade's notes:"); [print("   ", n) for n in bad.notes]
snaps, _, _ = market(D)
t0 = datetime.fromisoformat(bad.entry_time).timestamp(); t1 = datetime.fromisoformat(bad.exit_time).timestamp()
side = "PE" if bad.signal_type in ("S8_FADE_PE", "S8_QUIET_PE") else "CE"      # the wall that was faded
print(f"\nminute by minute: NIFTY, the {bad.strike:.0f}{bad.option_type.value} we held, and the faded {bad.wall_strike:.0f} {side} wall's OI")
print("time      NIFTY   option  vs buy   wall OI   OI score (exit when < -1)   wall-25 stop at", bad.sl_spot)
series = []
for s in snaps:
    t = datetime.fromisoformat(s.ts).timestamp()
    p = s.points.get(bad.wall_strike); o = s.points.get(bad.strike)
    if p is None or o is None: continue
    series.append(p.pe_oi if side == "PE" else p.ce_oi)
    if t0 - 150 <= t <= t1 + 1 and (int(t - t0) % 120 < 30 or t >= t1 - 95 or abs(t - t0) < 100):
        ltp = o.ce_ltp if bad.option_type.value == "CE" else o.pe_ltp
        oim = ind.oim_score(series[-8:], 4)
        print(f"{s.ts[11:19]}  {s.spot:7.1f}  {ltp:6.2f}  {ltp/bad.entry_price-1:+6.1%}  {series[-1]:8,d}   {oim:+.0f}")
tk = load_ticks(D).get(bad.security_id)
import bisect
a, b = bisect.bisect_left(tk[0], t0), bisect.bisect_right(tk[0], t1)
px = tk[1][a:b]
print(f"\nduring the trade (ticks): best {max(px):.2f} ({max(px)/bad.entry_price-1:+.1%}), worst {min(px):.2f} ({min(px)/bad.entry_price-1:+.1%}); target was {bad.target1} (+4.9%), premium stop {bad.sl_premium} (-30%)")
print("NIFTY at entry", bad.entry_spot, "| low during the trade", min(s.spot for s in snaps if t0 <= datetime.fromisoformat(s.ts).timestamp() <= t1))
v2 = [t for t in run(D, ["S1_FADE_V2"], day_stop=0) if t.strategy == "S1_FADE_V2"]
print("\nV2's trades in the same window:"); [print("  ", fmt(t)) for t in v2 if "12:3" <= t.entry_time[11:15] <= "12:5"]
