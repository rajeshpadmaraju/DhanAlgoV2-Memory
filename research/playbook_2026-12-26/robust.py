"""Playbook study, step 5: the three rules that held in every year, pushed around.

    python robust.py      (backend's .venv; about a minute)

Each rule at nearby times, with other limits, other stops, stops filled at the worst price of the minute, and double
slippage. Fresh days = 16-24 Dec 2026, downloaded after the search and never seen by it.
"""
import os, pickle, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
import build as B          # noqa: E402
import rules as R          # noqa: E402
D, S, F = B.D, B.S, B.F

FRESH = B.LAST
MIN = {"10:00": 44, "10:15": 59, "10:30": 74, "10:45": 89, "11:00": 104, "11:30": 134, "11:45": 149, "12:00": 164, "12:15": 179, "12:30": 194}
TM = list(MIN.values())
STOPS = (.15, .20, .25, .30, .40, 9.0)
HOLDS = (60, 90, 120, 150, 999)
END = S.END


def day_job(a):
    x, c = a
    z = D.bench.Day(x)
    n = len(TM)
    r = dict(sell=np.full((n, len(STOPS), 3), np.nan), buy=np.full((n, 2, len(HOLDS), 2), np.nan), up=np.full(n, np.nan), down=np.full(n, np.nan))
    _, _, skew = D.option_reads(z, c)
    r["skew"] = skew[TM]
    OI = np.where(z.OI > 0, z.OI, np.nan)
    for j, t in enumerate(TM):
        sp, e = c[t], t + 1
        k = round(sp / 50) * 50
        oi = OI[t]
        above, below = z.K >= sp, z.K <= sp
        if np.nansum(oi[above, 0]) > 0 and np.nansum(oi[below, 1]) > 0:
            r["up"][j], r["down"][j] = z.K[above][np.nanargmax(oi[above, 0])] - sp, sp - z.K[below][np.nanargmax(oi[below, 1])]
        if z.ki(k) is None:
            continue
        legs = [D.filled(z, c, k, 0), D.filled(z, c, k, 1)]
        for q, stop in enumerate(STOPS):
            sells, late, worst = [], [], []
            for o, h, cl in legs:
                sells.append(o[e])
                hit = np.nonzero(h[e:END] >= o[e] * (1 + stop))[0]
                if len(hit):
                    m = e + int(hit[0])
                    late.append(cl[min(m + 1, END)])                       # bought back a minute late
                    worst.append(max(h[m], o[e] * (1 + stop)))             # at the worst price of the minute that tripped it
                else:
                    late.append(o[END]); worst.append(o[END])
            r["sell"][j, q] = B.money(late, sells), B.money(worst, sells), B.money(late, sells, 2 * S.SLIP)
        for sd, (o, h, cl) in enumerate(legs):
            if o[e] == o[e] and o[e] >= S.MIN_PREMIUM:
                for q, hold in enumerate(HOLDS):
                    x_ = min(e + hold, END)
                    r["buy"][j, sd, q] = B.money([o[e]], [o[x_]]), B.money([o[e]], [o[x_]], 2 * S.SLIP)
    r["dte"] = z.dte
    return r


def panel():
    f = B.OUT + "/robust.pkl"
    if os.path.exists(f):
        return pickle.load(open(f, "rb"))
    have = set(D.bench.ALL)
    P = F.frame("2022-01-01", "2026-12-31", "2022-01-01", lambda x: x in have)
    C = D.nifty("2022-01-01", "2026-12-31")
    names, dd = B.daily(C)
    pos = {x: i for i, x in enumerate(names)}
    atr10, atr50 = B.mean_before(dd[:, 1] - dd[:, 2], 10), B.mean_before(dd[:, 1] - dd[:, 2], 50)
    X = dict(days=P.days, range=np.full((len(P.days), len(TM)), np.nan), squeeze=np.full(len(P.days), np.nan), st=P.trend[:, TM])
    for d, x in enumerate(P.days):
        i, k = pos[x], C[x]
        if atr10[i] != atr10[i]:
            continue
        hi, lo = np.fmax.accumulate(np.nan_to_num(k[:, 1], nan=-np.inf)), np.fmin.accumulate(np.nan_to_num(k[:, 2], nan=np.inf))
        X["range"][d] = (hi[TM] - lo[TM]) / atr10[i]
        X["squeeze"][d] = atr10[i] / atr50[i]
    D.bench.pmap(D.bench.build, P.days)
    rows = D.bench.pmap(day_job, [(x, P.close[i]) for i, x in enumerate(P.days)])
    for k in rows[0]:
        X[k] = np.array([r[k] for r in rows])
    pickle.dump(X, open(f, "wb"))
    return X


def line(label, v, days, old):
    """v: rupees per day, NaN = no trade."""
    year = np.array([x[:4] for x in days])
    took = ~np.isnan(v) & old
    w = v[took]
    if len(w) < 5:
        return f"  {label:46} too few trades"
    daily = np.where(took, v, 0)[old]
    t = daily.mean() / daily.std(ddof=1) * len(daily) ** .5
    ys = [np.nansum(v[took & (year == y)]) for y in ("2022", "2023", "2024", "2025", "2026")]
    fresh = v[~old & ~np.isnan(v)]
    return (f"  {label:46} {len(w):4d} trades {np.mean(w > 0):4.0%} won {w.mean():+7,.0f} a trade  t {t:+.2f}  years up {sum(a > 0 for a in ys)}/5  "
            + " ".join(f"{a / 1000:+5.0f}k" for a in ys) + f"  worst {w.min():+,.0f}" + (f"  | fresh {len(fresh)}: {fresh.sum():+,.0f}" if len(fresh) else "  | fresh: none"))


def main():
    X = panel()
    days = np.array(X["days"])
    old = days <= FRESH
    cut = R.cuts_2026(R.load())["skew"]
    T = list(MIN)
    i = STOPS.index(.25)
    print(f"{len(days)} days; fresh days: {', '.join(days[~old])}\ncolumns: trades, won, average, t, years with profit, 2022 2023 2024 2025 2026 (thousands), worst day, fresh days\n")

    def one(j, stop=i, fill=0, limit=.65, dte=1):
        return np.where((X["dte"] == dte) & (X["range"][:, j] >= limit), X["sell"][:, j, stop, fill], np.nan)
    print("RULE 1  day before expiry + busy morning (range so far 0.65 of a normal day): sell both at 12:00, 25% stop per leg, out at 15:10")
    j = T.index("12:00")
    print(line("as found", one(j), days, old))
    for t in ("11:30", "11:45", "12:15", "12:30"):
        print(line(f"at {t}", one(T.index(t)), days, old))
    for lim in (.5, .8, 0):
        print(line(f"busy limit {lim}" if lim else "no busy condition", one(j, limit=lim), days, old))
    for q, s_ in enumerate(STOPS):
        if s_ != .25:
            print(line(f"stop {s_:.0%}" if s_ < 1 else "no stop", one(j, stop=q), days, old))
    print(line("stops filled at the minute's worst price", one(j, fill=1), days, old))
    print(line("double slippage", one(j, fill=2), days, old))
    for g in (0, 2):
        print(line(f"same rule, {g} days to expiry", one(j, dte=g), days, old))

    def two(j, stop=i, fill=0, gap=100, sq=.85):
        return np.where((X["up"][:, j] + X["down"][:, j] <= gap) & (X["squeeze"] < sq), X["sell"][:, j, stop, fill], np.nan)
    print("\nRULE 2  boxed in (biggest call OI above + biggest put OI below within 100 points) + daily ranges shrinking: sell both at 10:30")
    j = T.index("10:30")
    print(line("as found", two(j), days, old))
    for t in ("10:00", "10:15", "10:45", "11:00", "12:00"):
        print(line(f"at {t}", two(T.index(t)), days, old))
    for g in (50, 150):
        print(line(f"walls within {g} points", two(j, gap=g), days, old))
    for sq, name in ((.95, "ranges shrinking a little (0.95)"), (9, "no shrinking condition")):
        print(line(name, two(j, sq=sq), days, old))
    for q, s_ in enumerate(STOPS):
        if s_ != .25:
            print(line(f"stop {s_:.0%}" if s_ < 1 else "no stop", two(j, stop=q), days, old))
    print(line("stops filled at the minute's worst price", two(j, fill=1), days, old))
    print(line("double slippage", two(j, fill=2), days, old))

    def three(j, hold=2, slip=0, limit=.65, trend=True, c=cut, flip=False):
        sk = np.where(X["skew"][:, j] >= c[1], 1, np.where(X["skew"][:, j] <= c[0], -1, 0))
        s = np.where(sk == X["st"][:, j], sk, 0) if trend else sk
        s = np.where(X["range"][:, j] >= limit, s, 0) * (-1 if flip else 1)
        n = np.arange(len(days))
        return np.where(s != 0, X["buy"][n, j, np.where(s == 1, 0, 1), hold, slip], np.nan)
    print("\nRULE 3  busy day, IV skew and the short trend point the same way: buy that option at 12:00, sell after 120 minutes")
    j = T.index("12:00")
    print(line("as found", three(j), days, old))
    for t in ("11:00", "11:30", "11:45", "12:15", "12:30"):
        print(line(f"at {t}", three(T.index(t)), days, old))
    for q, h in enumerate(HOLDS):
        if h != 120:
            print(line(f"hold {h} minutes" if h < 900 else "hold to 15:10", three(j, hold=q), days, old))
    for lim in (.5, .8, 0):
        print(line(f"busy limit {lim}" if lim else "no busy condition", three(j, limit=lim), days, old))
    print(line("IV skew alone (no trend needed)", three(j, trend=False), days, old))
    print(line("skew limits 20% wider", three(j, c=[cut[0] - .2 * (cut[1] - cut[0]), cut[1] + .2 * (cut[1] - cut[0])]), days, old))
    print(line("double slippage", three(j, slip=1), days, old))
    print(line("the opposite trade (check)", three(j, flip=True), days, old))

    # together
    a, b, c = one(T.index("12:00")), two(T.index("10:30")), three(T.index("12:00"))
    tot = np.nan_to_num(a) + np.nan_to_num(b) + np.nan_to_num(c)
    any_ = ~np.isnan(a) | ~np.isnan(b) | ~np.isnan(c)
    print("\nALL THREE TOGETHER (10 lots each)")
    print(line("days with at least one trade", np.where(any_, tot, np.nan), days, old))
    both = (~np.isnan(a)).astype(int) + (~np.isnan(b)) + (~np.isnan(c))
    print(f"  days with 2 trades: {(both[old] == 2).sum()}, with 3: {(both[old] == 3).sum()}, of {old.sum()} days")
    m26 = np.array([x[:4] == "2026" for x in days])
    months = {}
    for x, v in zip(days[m26], tot[m26]):
        months[x[:7]] = months.get(x[:7], 0) + v
    print("  2026 by month: " + "  ".join(f"{k[5:]}: {v / 1000:+.0f}k" for k, v in months.items()))
    eq = np.cumsum(tot[old])
    print(f"  deepest fall from a peak, 2022-2026: {(np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max():,.0f}; worst day {tot[old].min():+,.0f}; best day {tot[old].max():+,.0f}")
    pickle.dump(dict(days=days, one=a, two=b, three=c), open(B.OUT + "/three_rules.pkl", "wb"))


if __name__ == "__main__":
    main()
