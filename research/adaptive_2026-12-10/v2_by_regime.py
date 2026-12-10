"""Version 2's 52 trades (and version 4's), sorted by the context reading at the moment of entry."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/profit_target_2026-12-10")
from lib import *
from regime_check import readings
import bisect, statistics
R, ctx = readings()
def reading_at(day, ts_iso):
    t = datetime.fromisoformat(ts_iso).timestamp(); ts = [x for x, _ in R[day]]
    return R[day][max(bisect.bisect_right(ts, t) - 1, 0)][1]
for sid in (V2, V4):
    per = all_days(sid, day_stop=0); rows = []
    for d in DAYS:
        for t in per[d]:
            r = reading_at(d, t.entry_time); sgn = 1 if t.option_type.value == "CE" else -1
            rows.append(dict(day=d[5:], t=t, r=r, sgn=sgn, aligned=sgn * r.score))
    print(f"\n===== {sid}: {len(rows)} trades, net {sum(x['t'].net_pnl for x in rows):+,.0f}")
    def show(label, g):
        if not g: return
        ds = {}
        for x in g: ds[x["day"]] = ds.get(x["day"], 0) + x["t"].net_pnl
        print(f"   {label:46s} {len(g):2d} trades, win {sum(x['t'].net_pnl > 0 for x in g)/len(g):4.0%}, total {sum(x['t'].net_pnl for x in g):+9,.0f}, avg {statistics.mean(x['t'].net_pnl for x in g):+7,.0f} | days +/-: {sum(v > 0 for v in ds.values())}/{sum(v < 0 for v in ds.values())}")
    print(" by regime at entry:")
    for reg in ("TREND_UP", "TREND_DOWN", "RANGE", "DEAD", "WARMUP"):
        show(reg, [x for x in rows if x["r"].regime == reg])
    print(" by regime and side:")
    show("trend regime, trade WITH it", [x for x in rows if (x["r"].regime, x["sgn"]) in (("TREND_UP", 1), ("TREND_DOWN", -1))])
    show("trend regime, trade AGAINST it", [x for x in rows if (x["r"].regime, x["sgn"]) in (("TREND_UP", -1), ("TREND_DOWN", 1))])
    print(" by score x trade direction (+ = context agrees with the trade):")
    for a, b in ((-9, -3), (-2, -1), (0, 0), (1, 2), (3, 9)):
        show(f"agreement {a:+d}..{b:+d}", [x for x in rows if a <= x["aligned"] <= b])
    print(" by single vote x trade direction:")
    for k in ("move60", "vs_mean", "day_pos", "oi_flow", "pcr", "levels"):
        for v, lab in ((1, "agrees"), (0, "neutral"), (-1, "disagrees")):
            show(f"{k} {lab}", [x for x in rows if x["r"].votes.get(k, 0) * x["sgn"] == v])
    print(" by other inputs:")
    for lab, f in (("range30 < 40", lambda x: x["r"].range30 < 40), ("range30 40-60", lambda x: 40 <= x["r"].range30 < 60), ("range30 >= 60", lambda x: x["r"].range30 >= 60),
                   ("straddle shrinking >2% in 30m", lambda x: x["r"].straddle_chg30 < -0.02), ("straddle flat", lambda x: -0.02 <= x["r"].straddle_chg30 <= 0.02), ("straddle growing >2%", lambda x: x["r"].straddle_chg30 > 0.02),
                   ("efficiency30 < 0.1", lambda x: x["r"].efficiency30 < 0.1), ("efficiency30 0.1-0.2", lambda x: 0.1 <= x["r"].efficiency30 < 0.2), ("efficiency30 >= 0.2", lambda x: x["r"].efficiency30 >= 0.2),
                   ("move30 with trade >= 20", lambda x: x["r"].move30 * x["sgn"] >= 20), ("move30 within 20", lambda x: abs(x["r"].move30) < 20), ("move30 against trade >= 20", lambda x: x["r"].move30 * x["sgn"] <= -20),
                   ("oi_flow30 with trade >= 5%", lambda x: x["r"].oi_flow30 * x["sgn"] >= 0.05), ("oi_flow30 within 5%", lambda x: abs(x["r"].oi_flow30) < 0.05), ("oi_flow30 against trade >= 5%", lambda x: x["r"].oi_flow30 * x["sgn"] <= -0.05),
                   ("day_pos: buying in the bottom third (CE) / top third (PE)", lambda x: (x["r"].day_pos if x["sgn"] == 1 else 1 - x["r"].day_pos) < 0.34),
                   ("day_pos: middle third", lambda x: 0.34 <= (x["r"].day_pos if x["sgn"] == 1 else 1 - x["r"].day_pos) < 0.67),
                   ("day_pos: buying CE in the top third / PE in the bottom third", lambda x: (x["r"].day_pos if x["sgn"] == 1 else 1 - x["r"].day_pos) >= 0.67)):
        show(lab, [x for x in rows if f(x)])
