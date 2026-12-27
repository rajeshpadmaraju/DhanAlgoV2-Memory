"""BTC + ETH daily trend following. Plan and pass mark are in README.md.
usage: python -I backtest.py find | check RULE"""
import csv, sys
from datetime import date
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
COINS = ("BTC", "ETH")
FIND = (date(2018, 4, 1), date(2021, 12, 31))
CHECK = (date(2022, 1, 1), date(2026, 12, 26))
COST = 0.0015
SHORT_TAX, LONG_TAX = 0.24, 0.15
RULES = ([f"avg{n}" for n in (20, 50, 100, 150, 200)] + [f"mom{n}" for n in (30, 60, 90, 120, 180)]
         + [f"high{n}" for n in (20, 50, 100)] + ["cross10/50", "cross20/100", "cross50/200"])


def load(coin, folder=HERE / "data", suffix="USDT_1d.csv"):
    rows = list(csv.DictReader(open(folder / f"{coin}{suffix}")))
    return ([date.fromisoformat(r["date"]) for r in rows],
            np.array([float(r["open"]) for r in rows]), np.array([float(r["close"]) for r in rows]))


def average(c, n):
    out = np.full(len(c), np.nan)
    s = np.concatenate([[0.0], np.cumsum(c)])
    out[n - 1:] = (s[n:] - s[:-n]) / n
    return out


def signal(rule, c):
    """1 = hold after this day's close, 0 = cash. Uses closes up to and including that day."""
    if rule == "hold":
        return np.ones(len(c), int)
    if rule.startswith("avg"):
        return (c > average(c, int(rule[3:]))).astype(int)
    if rule.startswith("mom"):
        n = int(rule[3:])
        s = np.zeros(len(c), int)
        s[n:] = c[n:] > c[:-n]
        return s
    if rule.startswith("cross"):
        a, b = map(int, rule[5:].split("/"))
        return (average(c, a) > average(c, b)).astype(int)
    n = int(rule[4:])
    s, on = np.zeros(len(c), int), 0
    for t in range(n - 1, len(c)):
        if not on and c[t] >= c[t - n + 1:t + 1].max():
            on = 1
        elif on and c[t] <= c[t - n // 2 + 1:t + 1].min():
            on = 0
        s[t] = on
    return s


def run(dates, opens, closes, sigs, start, end, cost=COST, tax=None, money=10_000.0, lag=0):
    """One account, equal starting money per coin. tax = (short, long) or None.
    Returns daily account values, closed trades and tax paid. Everything is sold on the last day."""
    i0, i1 = dates.index(start), dates.index(end)
    k = len(opens)
    cash, units, basis, since = [money / k] * k, [0.0] * k, [0.0] * k, [None] * k
    gain, carry, paid = {"s": 0.0, "l": 0.0}, 0.0, 0.0
    values, trades = [], []

    def sell(j, price, day):
        got = units[j] * price * (1 - cost)
        trades.append((j, since[j], day, got / basis[j] - 1, got - basis[j]))
        gain["l" if (day - since[j]).days > 365 else "s"] += got - basis[j]
        cash[j] += got
        units[j] = basis[j] = 0.0

    for t in range(i0, i1 + 1):
        for j in range(k):
            want = sigs[j][t - 1 - lag]
            if want and not units[j]:
                basis[j], since[j] = cash[j], dates[t]
                units[j], cash[j] = cash[j] * (1 - cost) / opens[j][t], 0.0
            elif not want and units[j]:
                sell(j, opens[j][t], dates[t])
            if t == i1 and units[j]:
                sell(j, closes[j][t], dates[t])
        if tax and (t == i1 or dates[t + 1].year != dates[t].year):
            s, l = gain["s"], gain["l"]
            if s < 0 or l < 0:                      # a loss on one side reduces the other
                s, l = (s + l, 0.0) if s >= -l and l < 0 else (0.0, s + l) if l >= -s and s < 0 else (min(s + l, 0.0), 0.0)
            net = max(s, 0) + max(l, 0)
            used = min(carry, net)
            use_s = min(used, max(s, 0))
            due = (max(s, 0) - use_s) * tax[0] + (max(l, 0) - (used - use_s)) * tax[1]
            carry += -used + max(-(s + l), 0)
            gain["s"] = gain["l"] = 0.0
            total = sum(cash[j] + units[j] * closes[j][t] for j in range(k))
            f = 1 - due / total                     # taken from every part of the account equally
            for j in range(k):
                cash[j] *= f; units[j] *= f; basis[j] *= f
            paid += due
        values.append(sum(cash[j] + units[j] * closes[j][t] for j in range(k)))
    return np.array(values), trades, paid


def stats(values, money=10_000.0):
    v = np.concatenate([[money], values])
    r = v[1:] / v[:-1] - 1
    return {"end": v[-1], "year": (v[-1] / money) ** (365 / len(r)) - 1,
            "sharpe": r.mean() / r.std() * 365 ** 0.5 if r.std() else 0.0,
            "fall": (v / np.maximum.accumulate(v) - 1).min()}


def luck(opens, sigs, i0, i1, cost=COST):
    """Slide the same in/out pattern to other dates; both coins move together.
    Returns the share of slides with a Sharpe / an end value at least as good as the real one."""
    rets = [np.diff(o[i0:i1 + 1]) / o[i0:i1] for o in opens]
    pos = [s[i0 - 1:i1 - 1] for s in sigs]
    n = len(rets[0])

    def score(shift):
        acct = 0
        for r, p in zip(rets, pos):
            q = np.roll(p, shift)
            turn = np.abs(np.diff(np.concatenate([[0], q])))
            acct = acct + np.cumprod((1 + q * r) * (1 - cost * turn))
        acct = np.concatenate([[len(rets)], acct]) / len(rets)
        d = acct[1:] / acct[:-1] - 1
        return d.mean() / d.std(), acct[-1]
    real = score(0)
    other = np.array([score(s) for s in range(30, n - 30)])
    return (other[:, 0] >= real[0]).mean(), (other[:, 1] >= real[1]).mean(), len(other)


def line(name, st, trades=None, extra=""):
    t = "" if trades is None else f"{len(trades):7d} {np.mean([x[3] > 0 for x in trades]):7.0%}"
    return f"{name:12s} {st['end']:10,.0f} {st['year']:8.1%} {st['sharpe']:7.2f} {st['fall']:8.1%} {t}{extra}"


HEAD = f"{'':12s} {'$10k ->':>10s} {'a year':>8s} {'sharpe':>7s} {'worst':>8s} {'trades':>7s} {'won':>7s}"


def table(d, o, c, span, tax=None, cost=COST):
    out = {}
    for rule in ["hold"] + RULES:
        v, tr, _ = run(d, o, c, [signal(rule, x) for x in c], *span, cost=cost, tax=tax)
        out[rule] = (stats(v), tr)
    return out


def main():
    data = [load(x) for x in COINS]
    d, o, c = data[0][0], [x[1] for x in data], [x[2] for x in data]
    assert data[1][0] == d
    if sys.argv[1] == "find":
        res = table(d, o, c, FIND)
        print("CHOOSING YEARS", *FIND, "- after costs, before tax, BTC + ETH\n" + HEAD)
        for r, (s, tr) in res.items():
            print(line(r, s, tr))
        print("\nchosen (best sharpe):", max(RULES, key=lambda r: res[r][0]["sharpe"]))
        return
    rule = sys.argv[2]
    assert rule in RULES
    sig, hold = [signal(rule, x) for x in c], [signal("hold", x) for x in c]
    tax = (SHORT_TAX, LONG_TAX)
    print("CHECKING YEARS", *CHECK, "- rule", rule)
    for title, tx in (("after costs, before tax", None), ("after costs and US tax", tax)):
        print(f"\n{title}\n{HEAD}")
        for name, idx in (("BTC+ETH", [0, 1]), ("BTC", [0]), ("ETH", [1])):
            for label, sg in (("rule", sig), ("hold", hold)):
                v, tr, paid = run(d, [o[i] for i in idx], [c[i] for i in idx], [sg[i] for i in idx], *CHECK, tax=tx)
                print(line(f"{name} {label}", stats(v), tr, f"  tax paid ${paid:,.0f}" if tx else ""))
    print("\nyear by year, BTC+ETH, after costs, before tax")
    vr, tr, _ = run(d, o, c, sig, *CHECK)
    vh, _, _ = run(d, o, c, hold, *CHECK)
    days = d[d.index(CHECK[0]):d.index(CHECK[1]) + 1]
    pr = ph = 10_000.0
    for y in range(2022, 2027):
        e = max(i for i, x in enumerate(days) if x.year == y)
        print(f"{y}  rule {vr[e] / pr - 1:8.1%}   hold {vh[e] / ph - 1:8.1%}")
        pr, ph = vr[e], vh[e]
    i0, i1 = d.index(CHECK[0]), d.index(CHECK[1])
    print("days holding:", *(f"{x} {s[i0 - 1:i1].mean():.0%}" for x, s in zip(COINS, sig)))
    a, b, n = luck(o, sig, i0, i1)
    print(f"\nluck test, {n} time-shifted copies: {a:.1%} had as good a sharpe, {b:.1%} made as much money")
    res = table(d, o, c, CHECK)
    print("\nALL 16 RULES, checking years, after costs, before tax\n" + HEAD)
    for r, (s, t) in res.items():
        print(line(r, s, t))
    h = res["hold"][0]
    print("better sharpe than holding:", sum(res[r][0]["sharpe"] > h["sharpe"] for r in RULES), "of 16;",
          "more money than holding:", sum(res[r][0]["end"] > h["end"] for r in RULES), "of 16")
    print("\nother costs and a late trade, BTC+ETH, before tax\n" + HEAD)
    for label, cost, lag in (("0.07% side", .0007, 0), ("0.15% side", .0015, 0), ("0.30% side", .003, 0),
                             ("0.60% side", .006, 0), ("1 day late", .0015, 1)):
        v, t, _ = run(d, o, c, sig, *CHECK, cost=cost, lag=lag)
        print(line(label, stats(v), t))


if __name__ == "__main__":
    main()
