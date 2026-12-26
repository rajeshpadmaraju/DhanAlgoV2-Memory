"""AV1-AV5 as built: the table of 2025 and 2026 from history_trades.pkl (10 lots, after charges and slippage)."""
import os, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
H = pickle.load(open(f"{HERE}/history_trades.pkl", "rb"))
IDS = sorted({t["s"] for t in H["trades"]})
for year in ("2025", "2026"):
    days = [d for d in H["days"] if d[:4] == year]
    print(f"\n{year}: {len(days)} days ({days[0]} to {days[-1]})")
    print(f"{'':22} {'trades':>6} {'won':>5} {'net':>11} {'per trade':>9} {'t':>5} {'months up':>9} {'w/o best 5':>11} {'worst day':>10} {'deepest fall':>12}")
    for s in IDS + ["all"]:
        x = [t for t in H["trades"] if t["day"][:4] == year and (s == "all" or t["s"] == s)]
        by = {d: 0.0 for d in days}
        for t in x:
            by[t["day"]] += t["net"]
        v = np.array(list(by.values()))
        months = {}
        for d, a in by.items():
            months[d[:7]] = months.get(d[:7], 0) + a
        eq = np.cumsum(v)
        print(f"{s:22} {len(x):6} {np.mean([t['net'] > 0 for t in x]):5.0%} {v.sum():11,.0f} {v.sum() / len(x):9,.0f} {v.mean() / v.std(ddof=1) * len(v) ** .5:5.1f} "
              f"{sum(a > 0 for a in months.values()):6}/{len(months):<2} {np.sort(v)[:-5].sum():11,.0f} {v.min():10,.0f} {(np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max():12,.0f}")
    why = {}
    for t in H["trades"]:
        if t["day"][:4] == year:
            why[t["reason"]] = why.get(t["reason"], 0) + 1
    print("exits:", ", ".join(f"{k} {n}" for k, n in sorted(why.items(), key=lambda kv: -kv[1])))
