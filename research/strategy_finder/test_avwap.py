"""Checks of the AVWAP idea. Run: <backend>/.venv/bin/python -m pytest -q test_avwap.py   (2025 data only)"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D          # noqa: E402
import finder as F        # noqa: E402
from ideas import avwap as AV  # noqa: E402

FIRST, LAST = "2025-02-03", "2025-03-28"


def small(change=None):
    C = D.nifty(FIRST, LAST)
    days = list(C)
    ohlc, vol = np.stack([C[x] for x in days]), AV.option_volume(days)
    if change:
        change(ohlc, vol)
    P = D.Period()
    P.all_days, P.av = days, AV.lines(days, ohlc, vol)
    P.candles = {tf: D.candles({x: ohlc[i] for i, x in enumerate(days)}, tf) for tf in D.TFS}
    return P, ohlc, vol


def test_lines_equal_a_plain_sum():
    P, ohlc, vol = small()
    tp, n = ((ohlc[:, :, 1] + ohlc[:, :, 2] + ohlc[:, :, 3]) / 3), len(P.all_days)
    d, m = 20, 200

    def plain(d0, m0):
        p, w = np.r_[tp[d0, m0:], tp[d0 + 1:d].ravel(), tp[d, :m + 1]] if d0 < d else tp[d, m0:m + 1], None
        w = np.r_[vol[d0, m0:], vol[d0 + 1:d].ravel(), vol[d, :m + 1]] if d0 < d else vol[d, m0:m + 1]
        ok = ~np.isnan(p)
        return (p[ok] * w[ok]).sum() / w[ok].sum(), (((p[ok] - (p[ok] * w[ok]).sum() / w[ok].sum()) ** 2 * w[ok]).sum() / w[ok].sum()) ** .5
    i = d * 375 + m
    for name, (d0, m0) in {"day": (d, 0), "2day": (d - 1, 0),
                           "lo:day extreme": (d, int(np.nanargmin(ohlc[d, :m + 1, 2]))), "hi:day extreme": (d, int(np.nanargmax(ohlc[d, :m + 1, 1]))),
                           "lo:yday extreme": (d - 1, int(np.nanargmin(ohlc[d - 1, :, 2]))),
                           "hi:swing extreme": (d - 5 + int(np.nanargmax(ohlc[d - 5:d, :, 1])) // 375, int(np.nanargmax(ohlc[d - 5:d, :, 1])) % 375)}.items():
        a, sd = plain(d0, m0)
        np.testing.assert_allclose(P.av[name][0][i], a, rtol=1e-10, err_msg=name)
        np.testing.assert_allclose(P.av[name][1][i], sd, rtol=1e-5, atol=1e-4, err_msg=name)
        assert P.av[name][2][i] == (d - d0) * 375 + m - m0
    import datetime as dt
    wk = next(j for j in range(d, -1, -1) if dt.date.fromisoformat(P.all_days[j]).weekday() == 0 or j == 0)
    np.testing.assert_allclose(P.av["week"][0][i], plain(wk, 0)[0], rtol=1e-10)
    e = D.bench.EXP[P.all_days[d]]
    first = min(j for j in range(n) if D.bench.EXP[P.all_days[j]] == e)
    np.testing.assert_allclose(P.av["expiry"][0][i], plain(first, 0)[0], rtol=1e-10)


def test_signals_never_look_ahead():
    cut_day = 25
    g = np.random.default_rng(1)

    def change(ohlc, vol):
        ohlc[cut_day:] *= g.uniform(.97, 1.03, ohlc[cut_day:].shape[:2])[..., None]
        vol[cut_day:] *= g.uniform(.2, 5, vol[cut_day:].shape)
    A, B = small()[0], small(change)[0]
    for st in AV.SETTINGS:
        k, k2 = A.candles[st[1]], B.candles[st[1]]
        a, b = AV.signal(st, k, A), AV.signal(st, k2, B)
        cut = int(np.searchsorted(k["day"], cut_day))
        assert (a[:cut] == b[:cut]).all(), st
        assert (a[:cut] != 0).any(), st
        assert st[0] == "pinned" or (a[cut:] != b[cut:]).any(), st      # the changed prices jump too much to stay pinned


def test_exit_lines_and_partners_use_finished_candles_only():
    P = F.frame("2025-03-03", "2025-03-28", FIRST, lambda x: True, AV)
    k = P.candles[5]
    j = int(np.nonzero((k["day"] == P.index[10]) & (k["end"] == 104))[0][0])           # the 10:55-10:59 candle
    want = np.sign(k["c"][j] - AV.at(P, "week", k)[j])
    assert (P.mid_sign["week@5"][10, 104:109] == want).all()
    assert P.mid_sign["week@5"][10, 103] == np.sign(k["c"][j - 1] - AV.at(P, "week", k)[j - 1])
    assert (P.week_side[10, 104:109] == want).all()
