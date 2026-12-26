"""Anchored VWAP (AVWAP): the signals, the partners and the exits to try.

AVWAP = the volume-weighted average price since a chosen starting minute (the anchor). NIFTY has no volume of its own:
the weight of a minute is the volume traded in NIFTY options that minute (all strikes of Dhan's option history, calls and
puts), the price is NIFTY's own candle (high + low + close) / 3 from Dhan.

A signal looks at finished candles only and returns, per candle, +1 (buy the call), -1 (buy the put) or 0; for the
selling signal 1 = sell the straddle. Lines anchored at a low hold price up (support), lines anchored at a high hold it
down (resistance): the "low / high" anchors use the low's line for calls and the high's line for puts in a pullback, and
the other way round in a reclaim (a call when price gets back above the line from the high).
"""
import datetime as dt
import numpy as np
from data import TFS, bench

NAME = "avwap"
TITLE = "AVWAP (anchored VWAP)"
WORD = "AVWAP lines"
MID_EXIT = "exit on a close back across the AVWAP"
TOUCH = 0.0002                # a pullback counts when the candle's low comes within 0.02% of the line (about 5 points)
HELD = 3                      # candles that closed on the trend side before a pullback
AWAY = 6                      # candles that closed on the other side before a reclaim
YOUNG = 30                    # minutes: a line anchored at today's low / high (or open) is not used before this age
SWING_DAYS = 5
STRETCH = 2.0                 # standard deviations from the line
PIN = 6                       # candles in a row near the line before the straddle is sold

PLAIN = ("day", "2day", "week", "expiry")
PAIRS = ("day extreme", "yday extreme", "swing extreme")
ANCHOR_WORDS = {"day": "today's open", "2day": "yesterday's open", "week": "the week's open", "expiry": "the start of the expiry week",
                "day extreme": "today's low / high", "yday extreme": "yesterday's low / high", "swing extreme": "the 5-day low / high"}
BUY = ("pullback", "reclaim", "failed reclaim", "stretch")
SELL = ("pinned",)
SETTINGS = [(s, tf, a) for s in ("pullback", "reclaim") for tf in TFS for a in PLAIN + PAIRS] + \
           [("failed reclaim", tf, a) for tf in TFS for a in PLAIN] + \
           [("stretch", tf, a) for tf in TFS for a in ("day", "week", "expiry")] + \
           [("pinned", tf, w) for tf in TFS for w in (0.0005, 0.001)]
SIBLING = {"day": "2day", "2day": "day", "week": "expiry", "expiry": "week",
           "day extreme": "yday extreme", "yday extreme": "swing extreme", "swing extreme": "yday extreme"}


def label(setting):
    s, tf, a = setting
    if s == "pinned":
        return f"pinned within {a:.2%} of the AVWAP from today's open for {PIN} candles, {tf}-min candles"
    what = {"pullback": "pullback to", "reclaim": "reclaim of", "failed reclaim": "failed reclaim of", "stretch": f"{STRETCH:g} deviations away from"}[s]
    return f"{what} the AVWAP from {ANCHOR_WORDS[a]}, {tf}-min candles"


def neighbours(setting):
    """The settings next to this one: the next smaller / larger candle and the sibling anchor (or the other width)."""
    s, tf, a = setting
    i = TFS.index(tf)
    near = [(s, TFS[j], a) for j in (i - 1, i + 1) if 0 <= j < len(TFS)]
    other = (0.001 if a == 0.0005 else 0.0005) if s == "pinned" else SIBLING[a]
    return near + [x for x in [(s, tf, other)] if x in SETTINGS]


def mid_key(setting):
    """The exit line of a setting (the name price_day gave it)."""
    s, tf, a = setting
    if a in PAIRS:
        return f"mid{'sup' if s == 'pullback' else 'res'}:{a}@{tf}"
    return f"mid{a}@{tf}"


# ── The lines ────────────────────────────────────────────────────────────────
def option_volume(days):
    """[day, 375] volume traded in NIFTY options per minute (0 where there is no option file)."""
    have, out = set(bench.ALL), np.zeros((len(days), 375))
    for i, x in enumerate(days):
        if x in have:
            bench.build(x)
            out[i] = np.nansum(np.load(f"{bench.NPZ}/{x}.npz")["A"][4].astype("f8"), axis=(1, 2))
    return out


def running_extreme(v, low):
    """[day, 375]: the minute (within the day) of the lowest low / highest high so far, -1 before the first candle."""
    out = np.full(v.shape, -1)
    for d in range(len(v)):
        best, at = np.nan, -1
        for m in range(375):
            x = v[d, m]
            if x == x and (at < 0 or (x < best if low else x > best)):
                best, at = x, m
            out[d, m] = at
    return out


def lines(days, ohlc, vol):
    """{anchor name: (avwap, deviation, age in minutes)} as flat arrays over day * 375 + minute, known at the minute's end."""
    n = len(days)
    h, lo, c = ohlc[:, :, 1], ohlc[:, :, 2], ohlc[:, :, 3]
    tp = ((h + lo + c) / 3).ravel()
    ok = ~np.isnan(tp)
    base = tp[ok][0]
    w = np.where(ok, vol.ravel(), 0.0)
    x = np.where(ok, tp - base, 0.0)
    cw, cx, cxx = (np.r_[0.0, np.cumsum(v)] for v in (w, w * x, w * x * x))
    i = np.arange(n * 375)
    day = i // 375
    date = [dt.date.fromisoformat(d) for d in days]
    week = np.array([next(j for j in range(k, -1, -1) if j == 0 or date[j - 1].isocalendar()[:2] != date[k].isocalendar()[:2]) for k in range(n)])
    exp = [bench.EXP.get(d) for d in days]
    for k in range(n - 2, -1, -1):                                     # a day without option data belongs to the next day's series
        exp[k] = exp[k] or exp[k + 1]
    series = np.array([next(j for j in range(k, -1, -1) if j == 0 or exp[j - 1] != exp[k]) for k in range(n)])
    anchor = {"day": day * 375, "2day": np.where(day > 0, (day - 1) * 375, -1), "week": week[day] * 375, "expiry": series[day] * 375}
    for name, v, low in (("lo", lo, True), ("hi", h, False)):
        r = running_extreme(v, low).ravel()
        anchor[f"{name}:day extreme"] = np.where(r >= 0, day * 375 + r, -1)
        pick = np.nanargmin if low else np.nanargmax
        y = np.array([-1] + [(k - 1) * 375 + int(pick(v[k - 1])) for k in range(1, n)])
        anchor[f"{name}:yday extreme"] = y[day]
        s = np.array([-1] * SWING_DAYS + [(k - SWING_DAYS) * 375 + int(pick(v[k - SWING_DAYS:k].ravel())) for k in range(SWING_DAYS, n)])
        anchor[f"{name}:swing extreme"] = s[day]
    out = {}
    for name, a in anchor.items():
        a0 = np.maximum(a, 0)
        den = cw[i + 1] - cw[a0]
        with np.errstate(invalid="ignore", divide="ignore"):
            m = (cx[i + 1] - cx[a0]) / den
            var = (cxx[i + 1] - cxx[a0]) / den - m * m
        bad = (a < 0) | ~(den > 0) | ~ok
        out[name] = (np.where(bad, np.nan, m + base), np.where(bad, np.nan, np.sqrt(np.maximum(var, 0))), np.where(a < 0, -1, i - a))
    return out


def prepare(P, C, per_minute):
    """The lines of the period, the exit lines (the sign of close - line on each candle size) and the partners' arrays."""
    days = P.all_days
    ohlc = np.stack([C[x] for x in days])
    vol = option_volume(days)
    P.av = lines(days, ohlc, vol)
    for tf in TFS:
        k = P.candles[tf]
        for name in P.av:
            with np.errstate(invalid="ignore"):
                P.mid_sign[f"{name}@{tf}"] = np.nan_to_num(per_minute(tf, np.sign(k["c"] - at(P, name, k))))
    k = P.candles[5]
    cv = np.r_[0.0, np.cumsum(vol.ravel())]
    end = k["day"] * 375 + k["end"]
    v5 = cv[end + 1] - cv[np.maximum(end - 4, k["day"] * 375)]
    mean20 = np.full(len(v5), np.nan)
    if len(v5) > 20:
        mean20[20:] = np.lib.stride_tricks.sliding_window_view(v5, 20).mean(axis=1)[:-1]
    with np.errstate(invalid="ignore"):
        P.surge = per_minute(5, v5 > 1.5 * mean20) == 1
        P.week_side = np.nan_to_num(per_minute(5, np.sign(k["c"] - at(P, "week", k))))


def compose(P):
    """Exit prices of the low / high pairs: support = the low's line for calls and the high's for puts; resistance the reverse."""
    for a in PAIRS:
        for tf in TFS:
            lo, hi = f"midlo:{a}@{tf}", f"midhi:{a}@{tf}"
            for kind, (call, put) in (("sup", (lo, hi)), ("res", (hi, lo))):
                for book in (P.bo, P.bx):
                    book[f"mid{kind}:{a}@{tf}"] = np.stack([book[call][..., 0], book[put][..., 1]], -1)


# ── Signals ──────────────────────────────────────────────────────────────────
def at(P, name, k, what=0):
    return P.av[name][what][k["day"] * 375 + k["end"]]


def before(v, n):
    """v shifted by n candles (the value n candles ago)."""
    return np.r_[np.full(n, np.nan), v[:-n]] if n else v


def every(flag, n):
    """True when flag was true on each of the n candles before this one."""
    s = np.r_[0, np.cumsum(np.nan_to_num(flag).astype(int))]
    out = np.zeros(len(flag), bool)
    out[n:] = s[n:-1] - s[:-n - 1] == n
    return out


def first(sg):
    """Only the first candle of a run of the same signal."""
    return np.where(sg == np.r_[0, sg[:-1]], 0, sg)


def signal(setting, k, P):
    """k = candles of one size (dict of day, end, o, h, l, c); P holds the lines."""
    s, tf, a = setting
    o, h, lo, c = k["o"], k["h"], k["l"], k["c"]
    today = lambda n: before(k["day"].astype(float), n) == k["day"]            # noqa: E731  the candle n back is of the same day
    with np.errstate(invalid="ignore", divide="ignore"):
        if s == "pinned":
            av = at(P, "day", k)
            near = abs(c - av) / av <= a
            return (near & every(near, PIN - 1) & today(PIN - 1)).astype(int)
        if a in PAIRS:
            sup, res = (("lo", "hi") if s == "pullback" else ("hi", "lo"))
            up, dn = at(P, f"{sup}:{a}", k), at(P, f"{res}:{a}", k)            # the line a call uses, the line a put uses
            if a == "day extreme":
                up = np.where(at(P, f"{sup}:{a}", k, 2) >= YOUNG, up, np.nan)
                dn = np.where(at(P, f"{res}:{a}", k, 2) >= YOUNG, dn, np.nan)
        else:
            up = dn = at(P, a, k)
            if a == "day":
                up = dn = np.where(k["end"] >= YOUNG - 1, up, np.nan)
        same = today(HELD if s == "pullback" else AWAY) if a in ("day", "day extreme") else True
        if s == "pullback":
            buy = every(c > up, HELD) & (lo <= up * (1 + TOUCH)) & (c > up) & (c > o)
            sell = every(c < dn, HELD) & (h >= dn * (1 - TOUCH)) & (c < dn) & (c < o)
            return first(np.where(buy & same, 1, np.where(sell & same, -1, 0)))
        got_above, got_below = every(c < up, AWAY) & (c > up) & same, every(c > dn, AWAY) & (c < dn) & same
        if s == "reclaim":
            return np.where(got_above, 1, np.where(got_below, -1, 0))
        if s == "failed reclaim":
            return np.where((before(got_above * 1.0, 1) == 1) & (c < up), -1, np.where((before(got_below * 1.0, 1) == 1) & (c > dn), 1, 0))
        if s == "stretch":
            z = (c - up) / at(P, a, k, 1)
            far_up, far_dn = z >= STRETCH, z <= -STRETCH
            return np.where(far_up & ~(before(far_up * 1.0, 1) == 1), -1, np.where(far_dn & ~(before(far_dn * 1.0, 1) == 1), 1, 0))
    raise KeyError(s)


# ── Partners ─────────────────────────────────────────────────────────────────
def _both(a):
    return a, a


PARTNERS = {
    "EMA 20/50 trend": lambda p: (p.trend > 0, p.trend < 0),
    "ADX under 20": lambda p: _both(p.adx < 20),
    "ADX over 25": lambda p: _both(p.adx > 25),
    "RSI extreme": lambda p: _both(p.rsi_extreme),
    "09:20-10:59": lambda p: _both(p.minute < 105),
    "11:00-13:29": lambda p: _both((p.minute >= 105) & (p.minute < 255)),
    "13:30-14:45": lambda p: _both(p.minute >= 255),
    "15-min OI flow": lambda p: (p.flow > 0, p.flow < 0),
    "OI wall within 25": lambda p: _both(p.wall),
    "IV skew": lambda p: (p.skew > p.skew_cut[1], p.skew < p.skew_cut[0]),
    "expiry day": lambda p: _both(p.expiry[:, None] & (p.minute >= 0)),
    "not expiry day": lambda p: _both(~p.expiry[:, None] & (p.minute >= 0)),
    "option volume surge": lambda p: _both(p.surge),
    "same side of the week's AVWAP": lambda p: (p.week_side > 0, p.week_side < 0),
}
DIRECTION = ("EMA 20/50 trend", "15-min OI flow", "IV skew", "same side of the week's AVWAP")          # these alone say call or put
SELL_PARTNERS = ("ADX under 20", "ADX over 25", "09:20-10:59", "11:00-13:29", "13:30-14:45", "expiry day", "not expiry day", "option volume surge")
SEEN_2026 = {"IV skew": "IV skew was looked at on 2026 on 21 Dec", "OI wall within 25": "the 25-point wall was looked at on 2026 on 22 Dec",
             "expiry day": "expiry-day trades were looked at on 2026 on 21 and 26 Dec"}


def partners_for(setting):
    return tuple(PARTNERS) if setting[0] in BUY else SELL_PARTNERS
