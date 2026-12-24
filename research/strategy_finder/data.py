"""Days, candles and indicators for the strategy finder.

NIFTY: Dhan's own 1-minute candles (data/server/nifty), never the option history's spot column.
Options: Dhan's 1-minute option history (ATM +-10 strikes, OHLC + OI + IV) through bench.Day.

Minutes are counted from 09:15 (0 = the 09:15 candle, 374 = 15:29). A value "at minute t" is known once minute t has
finished; a trade decided at t is filled in minute t+1.
"""
import csv, gzip, os, sys, datetime as dt
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "r_strategies_2026-12-16"))
import bench  # noqa: E402
from app.modules.strategies import config as cfg  # noqa: E402

NIFTY = B + "/data/server/nifty"
CACHE = B + "/data/server/history/finder"
TFS = (3, 5, 15)
SQUEEZE_DAYS = 5          # "recent days" for how narrow the bands are


class Period:
    """A period's candles, indicators and prices. Arrays are [day, minute]; day counts only the days traded."""


# ── NIFTY candles ────────────────────────────────────────────────────────────
def nifty(first: str, last: str) -> dict[str, np.ndarray]:
    """{day: [375, 4] open/high/low/close, NaN where Dhan has no candle} for first <= day <= last."""
    out = defaultdict(lambda: np.full((375, 4), np.nan))
    for y in range(int(first[:4]), int(last[:4]) + 1):
        with gzip.open(f"{NIFTY}/nifty-1m-{y}.csv.gz", "rt") as fh:
            for r in csv.DictReader(fh):
                if r["src"] == "spot":
                    continue
                t = dt.datetime.fromtimestamp(int(r["ts"]), dt.timezone.utc)      # ts is IST written as UTC
                m, x = t.hour * 60 + t.minute - 555, t.date().isoformat()
                if 0 <= m < 375 and first <= x <= last:
                    out[x][m] = [float(r[c]) for c in ("open", "high", "low", "close")]
    return dict(sorted(out.items()))


def candles(C: dict[str, np.ndarray], tf: int) -> dict[str, np.ndarray]:
    """All days' tf-minute candles in one row, as on the chart (the bands run on from yesterday).
    day = index of the day in C, end = the candle's last minute (its close is known then)."""
    rows = []
    for d, c in enumerate(C.values()):
        for a in range(0, 375, tf):
            w = c[a:a + tf]
            w = w[~np.isnan(w[:, 3])]
            if len(w):
                rows.append((d, min(a + tf, 375) - 1, w[0, 0], w[:, 1].max(), w[:, 2].min(), w[-1, 3]))
    a = np.array(rows, float)
    return dict(day=a[:, 0].astype(int), end=a[:, 1].astype(int), o=a[:, 2], h=a[:, 3], l=a[:, 4], c=a[:, 5])


# ── Indicators: the same formulas as the website (src/lib/nifty50/indicators.ts) ─────────────────────
def sma(v, n):
    out = np.full(len(v), np.nan)
    if len(v) >= n:
        out[n - 1:] = np.lib.stride_tricks.sliding_window_view(v, n).mean(axis=1)
    return out


def bollinger(c, n=20, width=2.0):
    mid, sd = sma(c, n), np.full(len(c), np.nan)
    if len(c) >= n:
        sd[n - 1:] = np.lib.stride_tricks.sliding_window_view(c, n).std(axis=1)
    return mid, mid + width * sd, mid - width * sd


def ema(v, n):
    out, k = np.full(len(v), np.nan), 2 / (n + 1)
    if len(v) < n:
        return out
    p = out[n - 1] = v[:n].mean()
    for i in range(n, len(v)):
        p = out[i] = v[i] * k + p * (1 - k)
    return out


def wilder(v, n, start=0):
    out = np.full(len(v), np.nan)
    if len(v) < start + n:
        return out
    p = out[start + n - 1] = v[start:start + n].mean()
    for i in range(start + n, len(v)):
        p = out[i] = (p * (n - 1) + v[i]) / n
    return out


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    g, l = wilder(np.maximum(d, 0), n, 1), wilder(np.maximum(-d, 0), n, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(np.isnan(g), np.nan, np.where(l == 0, 100.0, 100 - 100 / (1 + g / l)))


def adx(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc))); tr[0] = h[0] - l[0]
    up, dn = np.diff(h, prepend=h[0]), -np.diff(l, prepend=l[0])
    pdm, mdm = np.where((up > dn) & (up > 0), up, 0.0), np.where((dn > up) & (dn > 0), dn, 0.0)
    T, P, M = wilder(tr, n, 1), wilder(pdm, n, 1), wilder(mdm, n, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        pdi, mdi = 100 * P / T, 100 * M / T
        dx = np.where(pdi + mdi > 0, 100 * abs(pdi - mdi) / (pdi + mdi), np.nan)
    ok = np.where(~np.isnan(dx))[0]
    return wilder(np.nan_to_num(dx), n, ok[0]) if len(ok) else dx


def rank_of_last(v, n):
    """Share of the n values before each one that are smaller (0 = the smallest of them, 1 = the largest)."""
    out = np.full(len(v), np.nan)
    if len(v) > n:
        w = np.lib.stride_tricks.sliding_window_view(v, n + 1)
        ok = ~np.isnan(w).any(axis=1)
        out[n:][ok] = (w[ok, :-1] < w[ok, -1:]).mean(axis=1)
    return out


# ── One option day: missing prices filled in, open interest measurements ─────────────────────────────
def outside_price(z, s, q, k, sd):
    """Price of a strike that left Dhan's ATM +-10 window at minute q (as wing_check.model, 17 Dec 2026): the log price
    carried on in a straight line on the out-of-the-money side, intrinsic value + the other side on the in-the-money
    side. NaN when the strike is inside the window (only a missing print)."""
    c = z.C[q, :, sd]
    ok = np.where(~np.isnan(c) & (c > 0))[0]
    if len(ok) < 4:
        return np.nan
    a, b = (ok[-1], ok[-3]) if sd == 0 else (ok[0], ok[2])
    k1, k2, p1, p2 = z.K[a], z.K[b], c[a], c[b]
    if (sd == 0 and k <= k1) or (sd == 1 and k >= k1):
        if not ((sd == 0 and k < z.K[ok[0]]) or (sd == 1 and k > z.K[ok[-1]])):
            return np.nan
        o = outside_price(z, s, q, k, 1 - sd)
        return max(0.0, (s[q] - k) if sd == 0 else (k - s[q])) + (0.0 if np.isnan(o) else o)
    slope = (np.log(p2) - np.log(p1)) / abs(k2 - k1)
    return max(.05, min(p1, np.exp(np.log(p1) - slope * abs(k - k1))))


def filled(z, s, k, sd):
    """(open, high, close) of one strike for all 375 minutes without gaps."""
    i = z.ki(k)
    o, h, c = z.O[:, i, sd].copy(), z.H[:, i, sd].copy(), z.C[:, i, sd].copy()
    last = np.nan
    for q in np.where(np.isnan(c))[0]:
        v = outside_price(z, s, q, k, sd)
        c[q] = v if not np.isnan(v) else (c[q - 1] if q else np.nan)
    prev = np.r_[np.nan, c[:-1]]
    o = np.where(np.isnan(o), np.where(np.isnan(prev), c, prev), o)
    h = np.where(np.isnan(h), np.maximum(o, c), h)
    return o, h, c


def option_reads(z, s):
    """Per minute t, from the option data of minute t-1 (never the current minute):
    flow  15-minute writer flow as strategy 13: (put OI added - call OI added) / OI, strikes within 200 points
    wall  one of the 3 biggest call-OI strikes above / put-OI strikes below NIFTY is within 25 points of it
    skew  IV of the put 3 strikes below minus IV of the call 3 strikes above"""
    flow, wall, skew = np.full(375, np.nan), np.zeros(375, bool), np.full(375, np.nan)
    OI = np.where(z.OI > 0, z.OI, np.nan)
    IV = np.where(z.IV > 0, z.IV, np.nan)
    for t in range(1, 375):
        q = t - 1
        sp = s[q]
        if q >= cfg.S13_WINDOW_MIN:
            now, old = OI[q], OI[q - cfg.S13_WINDOW_MIN]
            use = (abs(z.K - sp) <= cfg.S13_BAND_POINTS) & ~np.isnan(now).any(1) & ~np.isnan(old).any(1)
            if use.any():
                add = (now[use] - old[use]).sum(0)
                flow[t] = (add[1] - add[0]) / old[use].sum()
        for side, ok in ((0, z.K > sp), (1, z.K < sp)):
            v = np.where(ok, np.nan_to_num(OI[q, :, side]), 0)
            top = [i for i in np.argsort(-v)[:3] if v[i] > 0]
            wall[t] |= any(abs(z.K[i] - sp) <= 25 for i in top)
        a = round(sp / 50) * 50
        i, j = z.ki(a - 150), z.ki(a + 150)
        if i is not None and j is not None:
            skew[t] = IV[q, i, 1] - IV[q, j, 0]
    return flow, wall, skew
