"""Tables of the B1-B9 history backtest: by year, by month, costs, sides, luck."""
import pickle, sys
from collections import defaultdict
import numpy as np
H = pickle.load(open("history_trades.pkl", "rb")); R = pickle.load(open("recorded_trades.pkl", "rb"))
T = H["trades"]; IDS = sorted({t["s"] for t in T}); DAYS = H["days"]
late = [t for t in R if t["day"] > "2026-12-15"]                              # 16-21 Dec: our recordings (the option history ends 15 Dec)
Y25 = [t for t in T if t["day"] < "2026"]; Y26 = [t for t in T if t["day"] >= "2026"] + late
lk = lambda v: f"{v:+,.0f}"   # noqa: E731
def stat(ts, days):
    net = np.array([t["net"] for t in ts]); by = defaultdict(float)
    for t in ts: by[t["day"]] += t["net"]
    v = np.array([by.get(d, 0.0) for d in days]); eq = np.cumsum(v); mo = defaultdict(float)
    for d, x in zip(days, v): mo[d[:7]] += x
    return dict(n=len(ts), won=(net > 0).mean(), net=net.sum(), avg=net.mean(), t=v.mean() / v.std(ddof=1) * len(v) ** .5, up=sum(x > 0 for x in mo.values()), m=len(mo),
                wo5=np.sort(v)[:-5].sum(), worst=v.min(), fall=(np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max(), win=net[net > 0].mean(), loss=net[net <= 0].mean())
for name, ts, days in (("2025", Y25, [d for d in DAYS if d < "2026"]), ("2026 (1 Jan - 21 Dec)", Y26, [d for d in DAYS if d >= "2026"] + sorted({t["day"] for t in late}))):
    print(f"\n{name}: {len(days)} days\n{'':22}{'trades':>7}{'won':>6}{'net':>13}{'per trade':>10}{'avg win':>9}{'avg loss':>9}{'t':>6}{'months up':>10}{'w/o best 5':>12}{'worst day':>11}{'deepest fall':>13}{'before costs*':>14}")
    for s in IDS + ["all"]:
        x = stat([t for t in ts if s in ("all", t["s"])], days)
        # before charges AND slippage: add back 0.5% a side
        raw = sum((t["p_out"] / .995 - t["p_in"] / 1.005) * 650 for t in ts if s in ("all", t["s"]))
        print(f"{s:22}{x['n']:7}{x['won']:6.0%}{lk(x['net']):>13}{lk(x['avg']):>10}{lk(x['win']):>9}{lk(x['loss']):>9}{x['t']:6.1f}{x['up']:>7}/{x['m']:<2}{lk(x['wo5']):>12}{lk(x['worst']):>11}{lk(-x['fall']):>13}{lk(raw):>14}")
for y, ts in (("2025", Y25), ("2026", Y26)):
    ms = [f"{y}-{m:02d}" for m in range(1, 13)]
    print(f"\n{y} month by month, net rupees\n{'':9}" + "".join(f"{s.split('_')[0]:>10}" for s in IDS) + f"{'all':>12}{'trades':>8}{'won':>6}")
    for m in ms:
        w = [t for t in ts if t["day"][:7] == m]
        print(f"{m:9}" + "".join(f"{lk(sum(t['net'] for t in w if t['s'] == s)):>10}" for s in IDS) + f"{lk(sum(t['net'] for t in w)):>12}{len(w):8}{np.mean([t['net'] > 0 for t in w]):6.0%}")
    print(f"{'total':9}" + "".join(f"{lk(sum(t['net'] for t in ts if t['s'] == s)):>10}" for s in IDS) + f"{lk(sum(t['net'] for t in ts)):>12}{len(ts):8}{np.mean([t['net'] > 0 for t in ts]):6.0%}")
    print(f"{'months +':9}" + "".join(f"{sum(sum(t['net'] for t in ts if t['s'] == s and t['day'][:7] == m) > 0 for m in ms):>10}" for s in IDS) + f"{sum(sum(t['net'] for t in ts if t['day'][:7] == m) > 0 for m in ms):>12}")
print("\n2026 month by month, trades")
for m in [f"2026-{m:02d}" for m in range(1, 13)]:
    print(f"{m:9}" + "".join(f"{sum(t['s'] == s and t['day'][:7] == m for t in Y26):>10}" for s in IDS))
print("\n16-21 Dec from our recordings:", {s.split("_")[0]: (sum(t["s"] == s for t in late), round(sum(t["net"] for t in late if t["s"] == s))) for s in IDS})
