"""Playbook study, step 1: every day's facts and the result of every kind of trade, for 2022-2026.

Run with the backend's .venv:  python build.py     (about a minute; writes data/server/history/playbook/panel.pkl)

NIFTY: Dhan's own 1-minute candles. Options: Dhan's 1-minute history (ATM +-10 strikes, OHLC, OI, IV).
A trade decided at the close of minute t is filled at the open of minute t+1. 10 lots (650), 0.5% slippage on every
fill, all charges. Nothing here looks at a later minute to decide.
"""
import os, pickle, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "strategy_finder"))
import data as D            # noqa: E402
import simulate as S        # noqa: E402
import finder as F          # noqa: E402

OUT = D.B + "/data/server/history/playbook"
TIMES = {"09:20": 4, "09:30": 14, "09:45": 29, "10:00": 44, "10:30": 74, "11:00": 104, "12:00": 164, "13:00": 224, "14:00": 284}
T = list(TIMES.values())
END, WING, QTY = S.END, 200, S.QTY
LAST = "2026-12-15"            # the search saw the days up to here; later days are kept apart as fresh days
BUY = ("30m", "60m", "120m", "1510", "trail20")
DEBIT = ("60m", "1510")
CREDIT = ("stop50", "hold")
STRADDLE = ("1510", "120m")
FLY = ("stops", "hold")


def money(buys, sells, slip=S.SLIP):
    """Net rupees: lists of prices bought and sold (one unit each), 10 lots."""
    if any(p != p for p in buys + sells):
        return np.nan
    b = sum(float(S.worse(p, 1, slip)) for p in buys) * QTY
    s = sum(float(S.worse(p, -1, slip)) for p in sells) * QTY
    return s - b - float(S.charges(b, s, len(buys) + len(sells)))


def day_job(a):
    x, c = a
    z = D.bench.Day(x)
    seen = {}

    def leg(k, sd):
        if (k, sd) not in seen:
            seen[(k, sd)] = None if z.ki(k) is None else D.filled(z, c, k, sd)
        return seen[(k, sd)]
    n = len(T)
    r = dict(buy=np.full((n, 2, len(BUY)), np.nan), debit=np.full((n, 2, len(DEBIT)), np.nan), credit=np.full((n, 2, len(CREDIT)), np.nan),
             straddle=np.full((n, len(STRADDLE)), np.nan), fly=np.full((n, len(FLY)), np.nan),
             straddle_pts=np.full(n, np.nan), iv=np.full(n, np.nan), up=np.full(n, np.nan), down=np.full(n, np.nan), pcr=np.full(n, np.nan))
    flow, _, skew = D.option_reads(z, c)
    r["flow"], r["skew"] = flow[T], skew[T]
    OI = np.where(z.OI > 0, z.OI, np.nan)
    IV = np.where(z.IV > 0, z.IV, np.nan)
    for j, t in enumerate(T):
        sp, e = c[t], t + 1
        k = round(sp / 50) * 50
        ce, pe, cw, pw = leg(k, 0), leg(k, 1), leg(k + WING, 0), leg(k - WING, 1)
        # what the option chain shows at the close of minute t
        oi = OI[t]
        above, below = z.K >= sp, z.K <= sp
        if np.nansum(oi[above, 0]) > 0 and np.nansum(oi[below, 1]) > 0:
            r["up"][j] = z.K[above][np.nanargmax(oi[above, 0])] - sp          # the biggest call open interest above
            r["down"][j] = sp - z.K[below][np.nanargmax(oi[below, 1])]        # the biggest put open interest below
        near = abs(z.K - sp) <= 200
        if np.nansum(oi[near, 0]) > 0:
            r["pcr"][j] = np.nansum(oi[near, 1]) / np.nansum(oi[near, 0])
        i = z.ki(k)
        if i is not None:
            r["iv"][j] = np.nanmean(IV[t, i]) if not np.isnan(IV[t, i]).all() else np.nan
        if ce is None or pe is None:
            continue
        r["straddle_pts"][j] = ce[2][t] + pe[2][t]
        # buying one option: side 0 = call (up), 1 = put (down)
        for sd, L, W in ((0, ce, cw), (1, pe, pw)):
            o, h, cl = L
            p = o[e]
            if p == p and p >= S.MIN_PREMIUM:
                seg = cl[e:END]
                peak = np.maximum(np.maximum.accumulate(seg), p)
                fell = np.nonzero(seg <= .8 * peak)[0]
                xs = (min(e + 30, END), min(e + 60, END), min(e + 120, END), END, e + int(fell[0]) + 1 if len(fell) else END)
                for q, x_ in enumerate(xs):
                    r["buy"][j, sd, q] = money([p], [o[x_]])
                if W is not None:                                              # the same, paid for partly by selling the option 200 points further
                    for q, x_ in enumerate((min(e + 60, END), END)):
                        r["debit"][j, sd, q] = money([p, W[0][x_]], [o[x_], W[0][e]])
        # selling a spread: side 0 = sell the put spread (wants up or flat), 1 = sell the call spread
        for sd, L, W in ((0, pe, pw), (1, ce, cw)):
            if W is None or L[0][e] != L[0][e] or L[0][e] < S.MIN_PREMIUM:
                continue
            hit = S.leg_stop(L[1], L[2], e, L[0][e], END, .5)
            if hit:
                r["credit"][j, sd, 0] = money([hit[1], W[0][e]], [L[0][e], W[2][hit[0]]])
            else:
                r["credit"][j, sd, 0] = money([L[0][END], W[0][e]], [L[0][e], W[0][END]])
            r["credit"][j, sd, 1] = money([L[0][END], W[0][e]], [L[0][e], W[0][END]])
        # selling both at-the-money options, 25% stop on each
        for q, stop_at in enumerate((END, min(e + 120, END))):
            buys, sells, wing_sells = [], [], []
            for L, W in ((ce, cw), (pe, pw)):
                hit = S.leg_stop(L[1], L[2], e, L[0][e], stop_at)
                sells.append(L[0][e])
                buys.append(hit[1] if hit else L[0][stop_at])
                if W is not None:
                    wing_sells.append(W[2][hit[0]] if hit else W[0][stop_at])
            r["straddle"][j, q] = money(buys, sells)
            if q == 0 and cw is not None and pw is not None:                   # the same with both wings bought (iron fly)
                r["fly"][j, 0] = money(buys + [cw[0][e], pw[0][e]], sells + wing_sells)
                r["fly"][j, 1] = money([ce[0][END], pe[0][END], cw[0][e], pw[0][e]], [ce[0][e], pe[0][e], cw[0][END], pw[0][END]])
    r["expiry"], r["dte"], r["exp"] = z.exp == x, z.dte, z.exp
    return r


def daily(C):
    """Per NIFTY day: open, high, low, close (full sessions only)."""
    names, rows = [], []
    for x, c in C.items():
        ok = ~np.isnan(c[:, 3])
        if ok.sum() >= 300:
            names.append(x)
            rows.append((c[ok][0, 0], np.nanmax(c[:, 1]), np.nanmin(c[:, 2]), c[ok][-1, 3]))
    return names, np.array(rows)


def index_days(name):
    """{day: [375, 4]} of another index (Sensex, Bank Nifty, India VIX): Dhan's own 1-minute candles."""
    import csv, gzip, glob, datetime as dt
    out = {}
    for f in sorted(glob.glob(f"{D.B}/data/server/index/{name}-1m-*.csv.gz")):
        with gzip.open(f, "rt") as fh:
            for r in csv.DictReader(fh):
                t = dt.datetime.fromtimestamp(int(r["ts"]), dt.timezone.utc)
                m, x = t.hour * 60 + t.minute - 555, t.date().isoformat()
                if 0 <= m < 375:
                    out.setdefault(x, np.full((375, 4), np.nan))[m] = [float(r[c]) for c in ("open", "high", "low", "close")]
    return dict(sorted(out.items()))


def other_indices(days, nifty_close, C):
    """Per day and time: Bank Nifty and Sensex against NIFTY (percent from the close of the first minute; the opening
    prints of the three indices are not taken at the same moment), and India VIX."""
    n = len(days)
    f = {k: np.full((n, len(T)), np.nan) for k in ("bank", "bank_lead", "sensex_lead", "vix", "vix_move")}
    g = {"vix_rank": np.full(n, np.nan)}
    I = {k: index_days(k) for k in ("banknifty", "sensex", "vix")}
    vd = [x for x, c in I["vix"].items() if (~np.isnan(c[:, 3])).sum() >= 300]
    vclose = {x: I["vix"][x][~np.isnan(I["vix"][x][:, 3])][-1, 3] for x in vd}
    vpos = {x: i for i, x in enumerate(vd)}
    for d, x in enumerate(days):
        k = C[x]
        ok = np.nonzero(~np.isnan(k[:, 3]))[0]
        n_open = k[ok[0], 3]
        moves = {}
        for name in ("banknifty", "sensex"):
            c = I[name].get(x)
            if c is None or np.isnan(c[:20, 0]).all():
                continue
            first = c[np.nonzero(~np.isnan(c[:, 3]))[0][0], 3]
            moves[name] = (F.ffill(c[:, 3]) / first - 1) * 100
        nm = (nifty_close[d] / n_open - 1) * 100
        v = I["vix"].get(x)
        i = vpos.get(x)
        if i is not None and i >= 60:
            before = np.array([vclose[y] for y in vd[i - 60:i]])
            g["vix_rank"][d] = (before < before[-1]).mean()                    # yesterday's close among the 60 days before
        for j, t in enumerate(T):
            if "banknifty" in moves:
                f["bank"][d, j], f["bank_lead"][d, j] = moves["banknifty"][t], moves["banknifty"][t] - nm[t]
            if "sensex" in moves:
                f["sensex_lead"][d, j] = moves["sensex"][t] - nm[t]
            if v is not None and i is not None and i >= 1:
                now = F.ffill(v[:, 3])[t]
                f["vix"][d, j], f["vix_move"][d, j] = now, now / vclose[vd[i - 1]] - 1
    return f, g


def mean_before(v, n):
    """Average of the n values before each one (NaN until there are n)."""
    out = np.full(len(v), np.nan)
    s = np.r_[0, np.cumsum(v)]
    out[n:] = (s[n:-1] - s[:-n - 1]) / n
    return out


def main():
    t0 = time.time()
    have = {x for x in D.bench.ALL if x <= LAST}
    P = F.frame("2022-01-01", LAST, "2022-01-01", lambda x: x in have)
    C = D.nifty("2022-01-01", LAST)
    names, dd = daily(C)
    pos = {x: i for i, x in enumerate(names)}
    o, h, l, c = dd.T
    atr10, atr50 = mean_before(h - l, 10), mean_before(h - l, 50)
    sma20, sma50 = mean_before(c, 20), mean_before(c, 50)
    X = dict(days=P.days, times=TIMES)
    n = len(P.days)
    f = {k: np.full((n, len(T)), np.nan) for k in ("gap", "drift", "mom30", "avg", "range", "or", "pd", "pc", "adx", "st")}
    g = {k: np.full(n, np.nan) for k in ("lt", "ret5", "atr", "squeeze", "yrange", "ybody")}
    for d, x in enumerate(P.days):
        i = pos[x]
        if i < 1 or np.isnan(atr10[i]):
            continue
        a = atr10[i]
        k = C[x]
        px = P.close[d]
        hi, lo = np.fmax.accumulate(np.nan_to_num(k[:, 1], nan=-np.inf)), np.fmin.accumulate(np.nan_to_num(k[:, 2], nan=np.inf))
        g["atr"][d], g["squeeze"][d] = a, a / atr50[i] if atr50[i] == atr50[i] else np.nan
        g["yrange"][d], g["ybody"][d] = (h[i - 1] - l[i - 1]) / a, (c[i - 1] - o[i - 1]) / a
        if sma50[i] == sma50[i]:
            g["lt"][d] = 1 if c[i - 1] > sma20[i] > sma50[i] else -1 if c[i - 1] < sma20[i] < sma50[i] else 0
        if i >= 6:
            g["ret5"][d] = c[i - 1] / c[i - 6] - 1
        for j, t in enumerate(T):
            p = px[t]
            f["gap"][d, j] = (o[i] - c[i - 1]) / a
            f["drift"][d, j] = (p - o[i]) / a
            f["mom30"][d, j] = (p - px[t - 30]) / a if t >= 30 else np.nan
            f["avg"][d, j] = (p - np.nanmean(px[:t + 1])) / a
            f["range"][d, j] = (hi[t] - lo[t]) / a
            f["or"][d, j] = (1 if p > hi[14] else -1 if p < lo[14] else 0) if t > 14 else np.nan
            f["pd"][d, j] = 1 if p > h[i - 1] else -1 if p < l[i - 1] else 0
            f["pc"][d, j] = (p - c[i - 1]) / a
            f["adx"][d, j], f["st"][d, j] = P.adx[d, t], P.trend[d, t]
    print(f"NIFTY facts: {n} days ({time.time() - t0:.0f} s)", flush=True)
    rows = D.bench.pmap(day_job, [(x, P.close[i]) for i, x in enumerate(P.days)])
    for k in rows[0]:
        X[k] = np.array([r[k] for r in rows])
    X.update(f); X.update(g)
    f2, g2 = other_indices(P.days, P.close, C)
    X.update(f2); X.update(g2)
    os.makedirs(OUT, exist_ok=True)
    pickle.dump(X, open(OUT + "/panel.pkl", "wb"))
    print(f"saved {OUT}/panel.pkl ({time.time() - t0:.0f} s)")
    for y in ("2022", "2023", "2024", "2025", "2026"):
        m = np.array([x[:4] == y for x in P.days])
        print(y, int(m.sum()), "days | sell both 09:20:", f"{np.nanmean(X['straddle'][m, 0, 0]):+,.0f}", "| iron fly 09:20:", f"{np.nanmean(X['fly'][m, 0, 0]):+,.0f}",
              "| buy call 10:00 hold 60m:", f"{np.nanmean(X['buy'][m, 3, 0, 1]):+,.0f}", "| missing:", int(np.isnan(X['straddle'][m, 0, 0]).sum()))


if __name__ == "__main__":
    main()
