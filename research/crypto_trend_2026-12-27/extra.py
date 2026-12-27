"""Extra looks AFTER the check. They explain the result; they do not change the verdict.
usage: python -I extra.py"""
import json, sys, urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import backtest as b

data = [b.load(x) for x in b.COINS]
d, o, c = data[0][0], [x[1] for x in data], [x[2] for x in data]
i0, i1 = d.index(b.CHECK[0]), d.index(b.CHECK[1])
sig = [b.signal("high20", x) for x in c]
v, tr, _ = b.run(d, o, c, sig, *b.CHECK)

print("1. DEPENDENCE ON A FEW TRADES (high20, BTC+ETH, checking years, before tax)")
tr.sort(key=lambda t: t[2])
g = sorted((t[3] for t in tr), reverse=True)
print(f"   average win {np.mean([x for x in g if x > 0]):.1%}, average loss {np.mean([x for x in g if x <= 0]):.1%}")
for n in (1, 3, 5):
    ends = []
    for j in (0, 1):
        best = set(g[:n])
        ends.append(5000 * np.prod([1 + t[3] for t in tr if t[0] == j and t[3] not in best]))
    print(f"   without the best {n} of {len(tr)} trades: $10,000 -> ${sum(ends):,.0f}")
for j, coin in enumerate(b.COINS):
    streak = worst = 0
    for t in (t for t in tr if t[0] == j):
        streak = streak + 1 if t[3] <= 0 else 0
        worst = max(worst, streak)
    print(f"   {coin}: longest run of losing trades {worst}")
full = np.concatenate([[10_000], v]); peak = np.maximum.accumulate(full)
under = longest = 0
for x, p in zip(full, peak):
    under = under + 1 if x < p else 0
    longest = max(longest, under)
print(f"   longest time below an earlier high: {longest} days; last high on {d[i0 - 1 + int(full.argmax())]}")

print("\n2. ALL 16 RULES MIXED EQUALLY (thought of after seeing the check, so weak evidence)")
rets = [np.diff(x[i0:i1 + 1]) / x[i0:i1] for x in o]
mix = [np.mean([b.signal(r, x) for r in b.RULES], axis=0)[i0 - 1:i1 - 1] for x in c]


def score(k):
    acct = sum(np.cumprod(1 + np.roll(p, k) * r - b.COST * np.abs(np.diff(np.concatenate([[0], np.roll(p, k)]))))
               for p, r in zip(mix, rets)) / 2
    q = np.concatenate([[1], acct]); x = q[1:] / q[:-1] - 1
    return x.mean() / x.std() * 365 ** .5, acct[-1], (q / np.maximum.accumulate(q) - 1).min()


real = score(0)
other = np.array([score(k)[:2] for k in range(30, len(rets[0]) - 30)])
print(f"   $10,000 -> ${real[1] * 1e4:,.0f}, sharpe {real[0]:.2f}, worst fall {real[2]:.1%}; "
      f"{(other[:, 0] >= real[0]).mean():.1%} of time-shifted copies had as good a sharpe")

print("\n3. BINANCE.US OWN PRICES")
us = {}
for coin in b.COINS:
    start, rows = int(datetime(2021, 6, 1, tzinfo=timezone.utc).timestamp() * 1000), {}
    while True:
        u = f"https://api.binance.us/api/v3/klines?symbol={coin}USDT&interval=1d&limit=1000&startTime={start}"
        page = json.loads(urllib.request.urlopen(u, timeout=30).read())
        for k in page:
            rows[datetime.fromtimestamp(k[0] / 1000, timezone.utc).date()] = (float(k[1]), float(k[4]), float(k[7]))
        if len(page) < 1000:
            break
        start = page[-1][0] + 86_400_000
    us[coin] = {x: y for x, y in rows.items() if x <= b.CHECK[1]}
days = sorted(set(us["BTC"]) & set(us["ETH"]))
print(f"   {len(days)} days {days[0]} to {days[-1]}, missing {(days[-1] - days[0]).days + 1 - len(days)}")
uo = [np.array([us[x][t][0] for t in days]) for x in b.COINS]
uc = [np.array([us[x][t][1] for t in days]) for x in b.COINS]
for j, coin in enumerate(b.COINS):
    glob = np.array([c[j][d.index(t)] for t in days])
    gap = np.abs(uc[j] / glob - 1)
    vol = np.median([us[coin][t][2] for t in days[-90:]])
    print(f"   {coin}: close differs by {np.median(gap):.2%} typically, {gap.max():.2%} at most; "
          f"median traded per day, last 90 days: ${vol:,.0f}")
us_sig = [b.signal("high20", x) for x in uc]
for label, tax in (("before tax", None), ("after US tax", (b.SHORT_TAX, b.LONG_TAX))):
    for name, s in (("rule", us_sig), ("hold", [b.signal("hold", x) for x in uc])):
        vv, tt, _ = b.run(days, uo, uc, s, *b.CHECK, tax=tax)
        print("   " + b.line(f"{name}", b.stats(vv), tt, "  " + label))
