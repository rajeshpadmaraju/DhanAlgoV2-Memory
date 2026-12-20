"""History check (16 Dec retest trades, 1-minute option history): the first S8 signal on the side of today's
EMA50/SMA200 cross, then stop for the day. 10 lots, after charges."""
import statistics as st
from collections import defaultdict
exec(open("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/history/cross_window_years.py").read().split('print(f"trades without')[0])
for year in ("2025", "2026"):
    for window in (True, False):
        xs = sorted([x for x in rows if x["s"] == "S8_ADAPTIVE" and x["day"].startswith(year)], key=lambda x: x["e"])
        took, done = [], set()
        for x in xs:
            if x["day"] in done or not (x["agree"] and x["today"]) or (window and not "10:00" <= hm(x["cross"]) < "14:30"):
                continue
            took.append(x); done.add(x["day"])
        net = [x["net"] for x in took]; n = len(net); sd = st.pstdev(net) if n > 1 else 0
        m = defaultdict(float)
        for x in took: m[x["day"][:7]] += x["net"]
        allnet = sum(x["net"] for x in xs)
        print(f"{year} {'10:00-14:30' if window else 'any time  '}: {n:3d} days traded of {len({x['day'] for x in xs})}, "
              f"{sum(v > 0 for v in net)} won ({sum(v > 0 for v in net)/n:.0%}), net {sum(net):+,.0f}, per trade {st.mean(net):+,.0f}, "
              f"t {st.mean(net)/(sd/n**0.5):+.1f}, months positive {sum(v > 0 for v in m.values())}/{len(m)}   | all S8 trades {allnet:+,.0f} ({len(xs)})")
