"""usage: python -I test_backtest.py"""
import sys
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import backtest as b


def near(x, y, tol=1e-9):
    assert abs(x - y) <= tol * max(1, abs(y)), (x, y)


def days(n, start=date(2021, 1, 1)):
    return [start + timedelta(i) for i in range(n)]


def test_no_look_ahead():
    c = b.load("BTC")[2]
    for rule in b.RULES:
        full = b.signal(rule, c)
        for cut in (250, 900, 2500):
            assert (b.signal(rule, c[:cut]) == full[:cut]).all(), rule


def test_rules_by_hand():
    c = np.array([1, 2, 3, 2, 1, 5.0])
    assert list(b.average(c, 3)[2:]) == [2, 7 / 3, 2, 8 / 3]
    c = b.load("ETH")[2]
    t = 1500
    assert b.signal("avg50", c)[t] == int(c[t] > c[t - 49:t + 1].mean())
    assert b.signal("mom90", c)[t] == int(c[t] > c[t - 90])
    assert b.signal("cross20/100", c)[t] == int(c[t - 19:t + 1].mean() > c[t - 99:t + 1].mean())


def test_trade_at_next_open_with_costs():
    d, o, c = days(5), np.array([10, 10, 20, 30, 40.0]), np.array([10, 15, 25, 35, 45.0])
    s = np.array([0, 1, 0, 0, 0])              # signal at day 1 close: buy open of day 2, sell open of day 3
    v, tr, _ = b.run(d, [o], [c], [s], d[1], d[4], cost=0.01)
    near(v[0], 10_000); near(v[1], 10_000 * .99 / 20 * 25); near(v[-1], 10_000 * .99 / 20 * 30 * .99)
    assert len(tr) == 1 and tr[0][1:3] == (d[2], d[3])


def test_tax():
    d = days(900)
    o = c = np.linspace(100, 200, 900)
    v, _, paid = b.run(d, [o], [c], [np.ones(900, int)], d[1], d[-1], cost=0, tax=(.24, .15))
    near(paid, 10_000 * (c[-1] / o[1] - 1) * .15)          # held over a year: long rate, once
    # +100% in year one (taxed 24%), then -50% in year two (no tax)
    p = np.full(900, 100.0); p[10:400] = 200.0; p[400:] = 100.0
    s = np.zeros(900, int); s[5:20] = 1; s[380:420] = 1
    v, tr, paid = b.run(d, [p], [p], [s], d[1], d[-1], cost=0, tax=(.24, .15))
    near(paid, 2_400); near(v[-1], (20_000 - 2_400) / 2)
    # loss first, then a gain in the next year: the loss is carried forward
    p = np.full(900, 100.0); p[10:400] = 50.0; p[400:] = 100.0
    v, tr, paid = b.run(d, [p], [p], [s], d[1], d[-1], cost=0, tax=(.24, .15))
    near(paid, 0); near(v[-1], 10_000)


def test_matches_a_second_calculation():
    """Same rule worked out a different way: open-to-open returns times position."""
    for coin in b.COINS:
        d, o, c = b.load(coin)
        s = b.signal("avg100", c)
        i0, i1 = d.index(b.FIND[0]), d.index(b.FIND[1])
        v, _, _ = b.run(d, [o], [c], [s], *b.FIND)
        p = s[i0 - 1:i1]
        move = np.append(o[i0 + 1:i1 + 1], c[i1]) / o[i0:i1 + 1]
        turns = np.abs(np.diff(np.concatenate([[0], p, [0]]))).sum()
        near(v[-1], 10_000 * np.prod(np.where(p == 1, move, 1)) * (1 - b.COST) ** turns, 1e-9)


for name, f in list(globals().items()):
    if name.startswith("test_"):
        f(); print("ok", name)
