"""Bollinger Bands: the signals, the partners and the exits to try.

A signal looks at finished candles only and returns, per candle, +1 (buy the call), -1 (buy the put) or 0; for a selling
signal 1 = sell the straddle. A partner returns two arrays per minute: may a call be bought, may a put be bought.
To test another idea, write another file like this one with the same names (NAME, SETTINGS, signal, PARTNERS, ...).
"""
import numpy as np
from data import SQUEEZE_DAYS, TFS, bollinger, rank_of_last

NAME = "bollinger"
NARROW = 0.20                 # among the narrowest 20% of the last 5 days
RECENT = 5                    # candles: a squeeze this recent still counts; the slope is measured over as many
TOUCH = 10                    # candles: the pullback needs a close beyond the outer band this recently

BUY = ("re-entry", "squeeze breakout", "band walk", "middle pullback")
SELL = ("quiet bands",)
# (signal, candle minutes, setting). The setting is the band width; for quiet bands, how narrow they must be
# (a band's rank among recent days does not depend on its width).
SETTINGS = [(s, tf, w) for s in BUY for tf in TFS for w in (2.0, 2.5)] + \
           [(s, tf, w) for s in SELL for tf in TFS for w in (0.20, 0.10)]


def label(setting):
    s, tf, w = setting
    return f"{s}, {tf}-min candles, " + (f"width {w}" if s in BUY else f"narrowest {w:.0%}")


def neighbours(setting):
    """The settings next to this one: the other width, and the next smaller / larger candle."""
    s, tf, w = setting
    other = [x[2] for x in SETTINGS if x[0] == s and x[1] == tf and x[2] != w]
    i = TFS.index(tf)
    return [(s, tf, o) for o in other] + [(s, TFS[j], w) for j in (i - 1, i + 1) if 0 <= j < len(TFS)]


def before(v, n):
    """v shifted by n candles (the value n candles ago)."""
    return np.r_[np.full(n, np.nan), v[:-n]] if n else v


def lately(flag, n):
    """True when flag was true on any of the last n candles (this one included)."""
    s = np.cumsum(flag.astype(int))
    return s - np.r_[np.zeros(n, int), s[:-n]] > 0


def signal(setting, k):
    """k = candles of one size (dict of o, h, l, c)."""
    s, tf, w = setting
    c = k["c"]
    mid, up, lo = bollinger(c, 20, w if s in BUY else 2.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        above, below = c > up, c < lo
        inside = (c <= up) & (c >= lo)
        rank = rank_of_last((up - lo) / mid, SQUEEZE_DAYS * 375 // tf)
        was_above, was_below = before(above * 1.0, 1) == 1, before(below * 1.0, 1) == 1
        if s == "re-entry":
            return np.where(was_below & inside, 1, np.where(was_above & inside, -1, 0))
        if s == "squeeze breakout":
            tight = before(lately(rank <= NARROW, RECENT) * 1.0, 1) == 1
            return np.where(tight & above & ~was_above, 1, np.where(tight & below & ~was_below, -1, 0))
        if s == "band walk":
            a2, b2 = before(above * 1.0, 2) == 1, before(below * 1.0, 2) == 1
            return np.where(above & was_above & ~a2, 1, np.where(below & was_below & ~b2, -1, 0))
        if s == "middle pullback":
            half = (up - mid) / w                                     # one standard deviation
            slope = (mid - before(mid, RECENT)) / half
            touched = (k["l"] <= mid) | (before(k["l"], 1) <= before(mid, 1))
            touched_dn = (k["h"] >= mid) | (before(k["h"], 1) >= before(mid, 1))
            buy = (slope >= .5) & lately(above, TOUCH) & touched & (c > mid) & (c > k["o"])
            sell = (slope <= -.5) & lately(below, TOUCH) & touched_dn & (c < mid) & (c < k["o"])
            sg = np.where(buy, 1, np.where(sell, -1, 0))
            return np.where(sg == np.nan_to_num(before(sg.astype(float), 1)), 0, sg)     # the first candle of a turn only
        if s == "quiet bands":
            return ((rank <= w) & inside).astype(int)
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
}
DIRECTION = ("EMA 20/50 trend", "15-min OI flow", "IV skew")          # these alone say call or put
SELL_PARTNERS = ("ADX under 20", "ADX over 25", "09:20-10:59", "11:00-13:29", "13:30-14:45", "expiry day", "not expiry day")
SEEN_2026 = {"IV skew": "IV skew was looked at on 2026 on 21 Dec", "OI wall within 25": "the 25-point wall was looked at on 2026 on 22 Dec",
             "expiry day": "expiry-day straddles were looked at on 2026 on 21 Dec"}


def partners_for(setting):
    return tuple(PARTNERS) if setting[0] in BUY else SELL_PARTNERS
