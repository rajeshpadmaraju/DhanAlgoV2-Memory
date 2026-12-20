"""S8, December recordings: after today's EMA50/SMA200 cross, take only the FIRST S8 signal on the cross's side, then
stop for the day. Two versions of 'today's cross': between 10:00 and 14:30, or at any time of the day."""
import pickle, datetime as dt
from collections import defaultdict
R = "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/cross_rule_recorded_days_2026-12-21"
src = open(R + "/run.py").read().split('code = {')[0]
exec(src)                                     # rows of 3-18 Dec with: day, s, e, k, ot, net, gap, cross ("up 10:16" / "... (11 Dec)")
def ok(r, window):
    up = r["cross"].startswith("up")
    if up != (r["ot"] == "CE") or "(" in r["cross"]:
        return False                          # against the cross, or the cross was on an earlier day
    t = r["cross"].split()[1]
    return ("10:00" <= t < "14:30") if window else True
s8 = sorted([r for r in rows if r["s"] == "S8_ADAPTIVE"], key=lambda r: (r["day"], r["e"]))
days = sorted({r["day"] for r in s8})
for window, name in ((True, "cross today between 10:00 and 14:30"), (False, "cross today, any time")):
    print(f"\n=== {name}: first same-side S8 signal, then stop for the day ===")
    print("| Day | Today's cross(es) | S8 signals that day (in order) | Taken | Net ₹ | S8 all that day |")
    print("|---|---|---|---|---|---|")
    tot, n, won, alln = 0.0, 0, 0, 0.0
    for d in days:
        xs = [r for r in s8 if r["day"] == d]
        first = next((r for r in xs if ok(r, window)), None)
        sigs = ", ".join(f"{r['e'][:5]} {r['ot']}" + (" ✔" if r is first else "") for r in xs)
        crosses = sorted({r["cross"] for r in xs if "(" not in r["cross"]})
        allday = sum(r["net"] for r in xs); alln += allday
        if first:
            tot += first["net"]; n += 1; won += first["net"] > 0
        print(f"| {dt.date.fromisoformat(d):%d %b %a} | {', '.join(crosses) or 'none before the signals'} | {sigs} | "
              f"{(first['e'][:5] + ' ' + str(first['k']) + ' ' + first['ot'] + ' (' + first['why'] + ')') if first else 'no trade'} | "
              f"{first['net']:+,.0f} | {allday:+,.0f} ({len(xs)}) |" if first else
              f"| {dt.date.fromisoformat(d):%d %b %a} | {', '.join(crosses) or 'none before the signals'} | {sigs} | no trade | — | {allday:+,.0f} ({len(xs)}) |")
    print(f"| **Total** | | | **{n} trades, {won} won** | **{tot:+,.0f}** | **{alln:+,.0f} ({len(s8)})** |")
