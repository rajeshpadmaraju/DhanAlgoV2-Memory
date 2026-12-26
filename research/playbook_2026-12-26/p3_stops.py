"""P3 with a stop: the base rule's own trades (12:00, hold 120 minutes), each sold earlier by one kind of stop.

    python p3_stops.py      (backend's .venv)

The base is locked: same days, same option, same buy. Only the sale changes. 10 lots, 0.5% slippage, all charges.
A stop on the option price is watched on every minute's low. Two fills: "at the stop" (a resting stop order that fills at
its price, or at the minute's open when the price gapped through it) and "a minute late" (sold at the close of the minute
that tripped it, as a 30-second check would do in a fast move).
"""
import numpy as np
import build as B
import robust as Rb
import rules as R

D, S = B.D, B.S
T = Rb.MIN["12:00"]
E, HOLD = T + 1, 120
YEARS = ("2022", "2023", "2024", "2025", "2026")


def trades():
    X = Rb.panel()
    days = np.array(X["days"])
    j = list(Rb.MIN).index("12:00")
    cut = R.cuts_2026(R.load())["skew"]
    sk = np.where(X["skew"][:, j] >= cut[1], 1, np.where(X["skew"][:, j] <= cut[0], -1, 0))
    s = np.where((sk == X["st"][:, j]) & (X["range"][:, j] >= .65), sk, 0)
    ok = (s != 0) & ~np.isnan(X["buy"][np.arange(len(days)), j, np.where(s == 1, 0, 1), 2, 0])
    return days[ok], s[ok], X["buy"][np.arange(len(days)), j, np.where(s == 1, 0, 1), 2, 0][ok]


VARIANTS = ([("base", None, None)] + [(f"stop {p}%", "prem", p / 100) for p in (10, 15, 20, 25, 30, 40, 50, 60)]
            + [(f"trailing stop {p}%", "trail", p / 100) for p in (15, 20, 30, 40)]
            + [(f"NIFTY {n} points against", "nifty", n) for n in (20, 30, 40, 50, 75)]
            + [(f"out at {m} min if losing", "time", m) for m in (30, 60, 90)]
            + [("stop 30% + sell half at +50%", "half", .3), ("stop 30%, moved to the buy price after +30%", "breakeven", .3)])


def job(a):
    x, side, c = a
    z = D.bench.Day(x)
    k = round(c[T] / 50) * 50
    sd = 0 if side == 1 else 1
    o, h, cl = D.filled(z, c, k, sd)
    i = z.ki(k)
    low = np.where(np.isnan(z.L[:, i, sd]), np.minimum(o, cl), z.L[:, i, sd])
    x_ = min(E + HOLD, S.END)
    p = o[E]
    out = {}
    for name, kind, v in VARIANTS:
        if kind is None:
            out[name] = (B.money([p], [o[x_]]),) * 2 + (x_ - E,)
            continue
        at = late = None
        q_hit = x_
        if kind in ("prem", "half", "breakeven"):
            level = p * (1 - v)
            half_done = False
            for q in range(E, x_):
                if kind == "breakeven" and q > E and np.nanmax(h[E:q]) >= p * 1.3:
                    level = p
                if kind == "half" and not half_done and h[q] >= p * 1.5:
                    half_done, half_q = True, q
                if low[q] <= level or o[q] <= level:
                    at, late, q_hit = min(level, o[q]), cl[q], q
                    break
            if kind == "half" and half_done and half_q <= q_hit:
                rest_at, rest_late = (at, late) if at is not None else (o[x_], o[x_])
                out[name] = ((B.money([p], [p * 1.5]) + B.money([p], [rest_at])) / 2, (B.money([p], [p * 1.5]) + B.money([p], [rest_late])) / 2, q_hit - E)
                continue
        elif kind == "trail":
            peak = p
            for q in range(E, x_):
                level = peak * (1 - v)
                if low[q] <= level or o[q] <= level:
                    at, late, q_hit = min(level, o[q]), cl[q], q
                    break
                peak = max(peak, h[q])
        elif kind == "nifty":
            for q in range(E, x_ - 1):
                if (c[q] - c[T]) * side <= -v:
                    at = late = o[q + 1]
                    q_hit = q + 1
                    break
        elif kind == "time":
            q = E + v
            if q < x_ and cl[q - 1] < p:
                at = late = o[q]
                q_hit = q
        if at is None:
            at = late = o[x_]
        out[name] = (B.money([p], [at]), B.money([p], [late]), q_hit - E)
    return out


def line(name, v, days, hit=None, base=None):
    year = np.array([x[:4] for x in days])
    ys = [v[year == y].sum() for y in YEARS]
    m = year == "2026"
    w = v[m]
    eq = np.cumsum(w)
    fall = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    better = "" if base is None else f"  years better than base {sum(a > b for a, b in zip(ys, base))}/5"
    stopped = "" if hit is None else f"  stopped {hit:4.0%}"
    return (f"{name:44} {np.mean(v > 0):4.0%} won {v.mean():+7,.0f} a trade  t {v.mean() / v.std(ddof=1) * len(v) ** .5:+.2f}  "
            + " ".join(f"{a / 1000:+5.0f}k" for a in ys) + f"  total {v.sum() / 1000:+6.0f}k  worst {v.min():+8,.0f}{stopped}{better}"
            + f"  || 2026: {w.sum() / 1000:+5.0f}k, without best 5 {np.sort(w)[:-5].sum() / 1000:+5.0f}k, deepest fall {fall / 1000:.0f}k"), ys


def main():
    days, side, base_net = trades()
    C = D.nifty("2022-01-01", "2026-12-31")
    rows = D.bench.pmap(job, [(x, s, B.F.ffill(C[x][:, 3])) for x, s in zip(days, side)])
    base = np.array([r["base"][0] for r in rows])
    assert np.allclose(base, base_net), "the base must equal the study's P3"
    print(f"P3 with stops: {len(days)} trades, 2022 to 24 Dec 2026 ({(np.array([x[:4] for x in days]) == '2026').sum()} in 2026). Columns: won, average, t, 2022 2023 2024 2025 2026, total, worst trade\n")
    text, by = line("base (locked): no stop", base, days)
    print(text)
    for fill, label in ((0, "FILLED AT THE STOP PRICE (a resting stop order)"), (1, "FILLED A MINUTE LATE (close of the minute that tripped it)")):
        print(f"\n{label}")
        for name, kind, v in VARIANTS[1:]:
            if fill == 1 and kind in ("nifty", "time"):
                continue
            w = np.array([r[name][fill] for r in rows])
            hit = np.mean([r[name][2] < min(HOLD, S.END - E) for r in rows])
            print(line(name, w, days, hit, by)[0])


if __name__ == "__main__":
    main()
