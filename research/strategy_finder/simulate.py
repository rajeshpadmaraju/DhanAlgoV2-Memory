"""Prices every possible trade of a day once, then replays any list of signals on those prices.

A trade decided at minute t is filled at the open of minute t+1, at the at-the-money strike of minute t's close.
Exits decided at the close of minute q are filled at the open of q+1. A sold leg's stop trips on the minute's high and
is bought back at the NEXT minute's close (what our recorded expiry days showed: 2-6% past the stop price).
"""
import numpy as np
from data import B, TFS, bench, cfg, filled  # noqa: F401

QTY, SLIP = 650, 0.005                       # 10 lots; the paper engine's 0.5% per fill
DAY_STOP = 1000.0 * 10                       # the user's rule: Rs 1,000 per lot
PAUSE = cfg.LAB_REENTRY_COOLDOWN_MIN         # minutes after an exit
MIN_PREMIUM = cfg.LAB_MIN_PREMIUM
FIRST, LAST = 4, 329                         # decided from 09:19's close (filled 09:20) to 14:44's (filled 14:45)
EXPIRY_BLOCK = 225                           # no fill from 13:00 on expiry day (engine rule)
END = 355                                    # 15:10
BUY_EXITS = ("30m", "60m", "mid", "trail20", "1510")
SELL_EXITS = ("60m", "1510")
LEG_STOP = 0.25


# ── Money ────────────────────────────────────────────────────────────────────
def charges(buy, sell, orders):              # bench.charges works on arrays as it is
    return bench.charges(buy, sell, orders)


def worse(p, sign, slip):
    """Fill price after slippage: at least 5 paise (sign +1 = we buy, -1 = we sell)."""
    return np.maximum(.05, p + sign * np.maximum(.05, p * slip)) if slip else p


def net_buy(p_in, p_out, slip=SLIP):
    b, s = worse(p_in, 1, slip) * QTY, worse(p_out, -1, slip) * QTY
    return s - b - charges(b, s, 2)


def net_straddle(legs_in, legs_out, slip=SLIP):
    """legs_in / legs_out: [..., 2] = CE, PE."""
    s, b = worse(legs_in, -1, slip).sum(-1) * QTY, worse(legs_out, 1, slip).sum(-1) * QTY
    return s - b - charges(b, s, 4)


# ── Every trade of one day ───────────────────────────────────────────────────
def leg_stop(high, close, start, entry, end, stop=LEG_STOP):
    """(minute, price) at which a sold leg is bought back by its stop, or None."""
    hit = np.nonzero(high[start:end] >= entry * (1 + stop))[0]
    if not len(hit):
        return None
    q = min(start + int(hit[0]) + 1, end)
    return q, close[q]


def price_day(get, c, mids):
    """get(strike, side) -> dict of [375] arrays: ask / bid (fill prices at the minute's start), high, close.
    c = NIFTY's closes, mids = {tf: [375] sign of (close - middle band) of the last finished candle, and its end}.
    Returns arrays by signal minute t: buy_in [375,2], buy_out {exit: [375,2]}, buy_x (exit minute), and for the
    straddle sell_in [375,2], sell_out {exit: [375,2]}, sell_x {exit: [375]}."""
    names = [e for e in BUY_EXITS if e != "mid"] + [f"mid{tf}" for tf in mids]
    bi = np.full((375, 2), np.nan)
    bo = {e: np.full((375, 2), np.nan) for e in names}
    bx = {e: np.zeros((375, 2), np.int16) for e in names}
    si = np.full((375, 2), np.nan)
    so = {e: np.full((375, 2), np.nan) for e in SELL_EXITS}
    sx = {e: np.zeros(375, np.int16) for e in SELL_EXITS}
    turn = {}
    for tf, sg in mids.items():              # first later minute whose finished candle is on the other side of the middle
        nxt = np.full(375, END, int)
        for t in range(FIRST, LAST + 1):
            if sg[t] != 0:
                d = np.nonzero(sg[t + 1:END] == -sg[t])[0]
                if len(d):
                    nxt[t] = t + 1 + d[0] + 1
        turn[tf] = np.minimum(nxt, END)
    for t in range(FIRST, LAST + 1):
        k = round(c[t] / 50) * 50
        legs = [get(k, 0), get(k, 1)]
        if legs[0] is None or legs[1] is None:
            continue
        e = t + 1
        for sd, L in enumerate(legs):
            p = L["ask"][e]
            si[t, sd] = L["bid"][e]
            if np.isnan(p) or p < MIN_PREMIUM:
                continue
            bi[t, sd] = p
            x = {"30m": min(e + 30, END), "60m": min(e + 60, END), "1510": END}
            cl = L["close"][e:END]
            peak = np.maximum(np.maximum.accumulate(cl), p)
            fell = np.nonzero(cl <= .8 * peak)[0]
            x["trail20"] = e + int(fell[0]) + 1 if len(fell) else END
            for tf in mids:
                x[f"mid{tf}"] = turn[tf][t]
            for n in names:
                bx[n][t, sd], bo[n][t, sd] = x[n], L["bid"][x[n]]
        for n, stop_at in (("60m", min(e + 60, END)), ("1510", END)):
            done = e
            for sd, L in enumerate(legs):
                hit = leg_stop(L["high"], L["close"], e, si[t, sd], stop_at)
                q, p = hit if hit else (stop_at, L["ask"][stop_at])
                so[n][t, sd], done = p, max(done, q)
            sx[n][t] = done
    return dict(bi=bi, bo=bo, bx=bx, si=si, so=so, sx=sx)


def history_prices(z, s):
    """get() for price_day from the 1-minute history: bought and sold at the minute's open (slippage added later)."""
    seen = {}

    def get(k, sd):
        if (k, sd) not in seen:
            if z.ki(k) is None:
                seen[(k, sd)] = None
            else:
                o, h, c = filled(z, s, k, sd)
                seen[(k, sd)] = dict(ask=o, bid=o, high=h, close=c)
        return seen[(k, sd)]
    return get


# ── Replaying signals ────────────────────────────────────────────────────────
def replay(day, t, net, x):
    """One position at a time, the pause after an exit, the day stop. Inputs sorted by day, minute.
    Returns the positions (indices) of the signals that became trades."""
    keep, cur, free, pnl = [], -1, -1, 0.0
    for i, (d, m, n, q) in enumerate(zip(day, t, net, x)):
        if d != cur:
            cur, free, pnl = d, -1, 0.0
        if m + 1 < free or pnl <= -DAY_STOP or n != n:
            continue
        keep.append(i)
        pnl += n
        free = q + PAUSE
    return keep
