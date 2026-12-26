"""Playbook study, step 2: the facts as yes/no conditions and up/down signals, and every rule built from them.

A rule = a time of day + a kind of trade + (for direction trades) one or two up/down signals, followed or faded
+ at most one condition; for selling both sides: one or two conditions.
All limits are fixed numbers in units of the 10-day average daily range ("ATR"), except four that are thirds of 2026
(skew, writer flow, put/call ratio, how expensive the options are): those are frozen and reused on the other years.
"""
import itertools, pickle
import numpy as np
import build as B

PANEL = B.OUT + "/panel.pkl"
MIN_TRADES = 30
DIR_PLAYS = [f"buy {e}" for e in B.BUY] + [f"debit spread {e}" for e in B.DEBIT] + [f"credit spread {e}" for e in B.CREDIT]
FLAT_PLAYS = [f"sell both {e}" for e in B.STRADDLE] + [f"iron fly {e}" for e in B.FLY]
TIMES = list(B.TIMES)


def load():
    return pickle.load(open(PANEL, "rb"))


def thirds(v):
    return [float(q) for q in np.nanquantile(v, (1 / 3, 2 / 3))]


def cuts_2026(X):
    m = np.array([x[:4] == "2026" for x in X["days"]])
    rich = X["straddle_pts"] / X["atr"][:, None]
    grp = np.minimum(X["dte"], 3)
    return dict(skew=thirds(X["skew"][m]), flow=thirds(X["flow"][m]), pcr=thirds(X["pcr"][m]),
                rich={int(g): [thirds(rich[m & (grp == g)][:, j]) for j in range(len(TIMES))] for g in range(4)})


def sign(v, limit):
    with np.errstate(invalid="ignore"):
        return np.where(v >= limit, 1, np.where(v <= -limit, -1, 0)).astype(np.int8)


def by_thirds(v, cut):
    with np.errstate(invalid="ignore"):
        return np.where(v >= cut[1], 1, np.where(v <= cut[0], -1, 0)).astype(np.int8)


def facts(X, cuts):
    """signals {name: [days, times] of +1 (up), -1 (down), 0}, conditions {name: [days, times] bool}."""
    n, T = X["gap"].shape
    wide = lambda v: np.repeat(np.asarray(v)[:, None], T, 1)                      # noqa: E731
    iv0 = X["iv"][:, :1]
    with np.errstate(invalid="ignore", divide="ignore"):
        iv_move = X["iv"] / iv0 - 1
    iv_move[:, 0] = 0
    sig = {
        "gap": sign(X["gap"], .2), "drift from open": sign(X["drift"], .2), "last 30 min": sign(X["mom30"], .1),
        "long trend": wide(np.nan_to_num(X["lt"])).astype(np.int8), "5-day move": wide(sign(X["ret5"], .01)),
        "short trend": np.nan_to_num(X["st"]).astype(np.int8), "vs day average": sign(X["avg"], .05),
        "outside yesterday's range": np.nan_to_num(X["pd"]).astype(np.int8), "vs yesterday's close": sign(X["pc"], .15),
        "outside first 15 min": np.nan_to_num(X["or"]).astype(np.int8), "more room to the OI wall": sign(X["up"] - X["down"], 50),
        "IV skew": by_thirds(X["skew"], cuts["skew"]), "writer flow": by_thirds(X["flow"], cuts["flow"]),
        "put/call OI": by_thirds(X["pcr"], cuts["pcr"]), "yesterday's candle": wide(sign(X["ybody"], .3)),
        "IV falling": sign(-np.nan_to_num(iv_move), .03),
        "Bank Nifty from open": sign(np.nan_to_num(X["bank"]), .2), "Bank Nifty stronger than NIFTY": sign(np.nan_to_num(X["bank_lead"]), .15),
        "Sensex stronger than NIFTY": sign(np.nan_to_num(X["sensex_lead"]), .04), "VIX falling": sign(-np.nan_to_num(X["vix_move"]), .03),
    }
    days = X["days"]
    exp = np.array(X["exp"])
    month_last = {}
    for e in sorted(set(exp)):
        month_last[e[:7]] = e
    monthly = np.array([month_last[e[:7]] == e for e in exp])
    wd = np.array([np.datetime64(x).astype("datetime64[D]").astype(int) % 7 for x in days])      # 1970-01-01 was a Thursday
    wd = (wd + 3) % 7                                                                              # 0 = Monday
    rich = X["straddle_pts"] / X["atr"][:, None]
    grp = np.minimum(X["dte"], 3)
    rich3 = np.zeros((n, T), np.int8)
    for g in range(4):
        for j in range(T):
            rich3[grp == g, j] = by_thirds(rich[grp == g, j], cuts["rich"][g][j])
    with np.errstate(invalid="ignore"):
        cond = {
            "any day": np.ones((n, T), bool),
            "expiry day": wide(X["expiry"]), "1 day to expiry": wide(X["dte"] == 1), "2 days to expiry": wide(X["dte"] == 2),
            "3+ days to expiry": wide(X["dte"] >= 3), "not expiry day": wide(~X["expiry"]),
            "monthly expiry day": wide(X["expiry"] & monthly), "monthly expiry week": wide(monthly),
            "Monday": wide(wd == 0), "Tuesday": wide(wd == 1), "Wednesday": wide(wd == 2), "Thursday": wide(wd == 3), "Friday": wide(wd == 4),
            "daily ranges shrinking": wide(X["squeeze"] < .85), "daily ranges growing": wide(X["squeeze"] > 1.15),
            "yesterday narrow": wide(X["yrange"] < .7), "yesterday wide": wide(X["yrange"] > 1.3),
            "flat open": abs(X["gap"]) < .1, "big gap": abs(X["gap"]) >= .4,
            "quiet so far": X["range"] < .4, "busy so far": X["range"] >= .65,
            "near the open price": abs(X["drift"]) < .1, "far from the open price": abs(X["drift"]) >= .4,
            "strong short trend (ADX 40+)": X["adx"] >= 40, "no short trend (ADX under 25)": X["adx"] < 25,
            "options expensive": rich3 == 1, "options cheap": rich3 == -1,
            "IV rising today": iv_move >= .03, "IV falling today": iv_move <= -.03,
            "OI walls close (100 points)": X["up"] + X["down"] <= 100, "OI walls far (300 points)": X["up"] + X["down"] >= 300,
            "VIX high (top third of 60 days)": wide(X["vix_rank"] >= 2 / 3), "VIX low (bottom third of 60 days)": wide(X["vix_rank"] <= 1 / 3),
            "VIX up 3% today": X["vix_move"] >= .03, "VIX down 3% today": X["vix_move"] <= -.03,
            "long trend up": wide(X["lt"] == 1), "long trend down": wide(X["lt"] == -1), "long trend mixed": wide(X["lt"] == 0),
        }
    return sig, cond


def specs(names):
    """Direction rules: one signal; two that agree; two that disagree (follow the first)."""
    out = [("one", i, i) for i in range(len(names))]
    for i, j in itertools.combinations(range(len(names)), 2):
        out += [("agree", i, j), ("against", i, j)]
    return out


def spec_name(names, s):
    k, i, j = s
    return names[i] if k == "one" else f"{names[i]} and {names[j]} agree" if k == "agree" else f"{names[i]} against {names[j]}"


def spec_signals(D, SP):
    """D [signals, days] -> [specs, days] of +1 / -1 / 0."""
    out = np.zeros((len(SP), D.shape[1]), np.int8)
    for q, (k, i, j) in enumerate(SP):
        a, b = D[i], D[j]
        out[q] = a if k == "one" else np.where(a == b, a, 0) if k == "agree" else np.where(a == -b, a, 0)
    return out


def outcomes(X, j):
    """Direction trades [days, side, plays] and flat trades [days, plays] at time j; expiry day from 13:00: none."""
    d = np.concatenate([X["buy"][:, j], X["debit"][:, j], X["credit"][:, j]], -1)
    f = np.concatenate([X["straddle"][:, j], X["fly"][:, j]], -1)
    if B.T[j] + 1 >= B.S.EXPIRY_BLOCK:
        d, f = d.copy(), f.copy()
        d[X["expiry"]] = np.nan
        f[X["expiry"]] = np.nan
    return d, f


def tvalue(total, squares, n_days):
    mean = total / n_days
    var = np.maximum(squares - total * total / n_days, 0) / (n_days - 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(var > 0, mean / np.sqrt(var / n_days), 0.0)


class Search:
    """All rules on one set of days. Results: dir_* [times, follow/fade, specs, conditions, plays], flat_* [times, cond, cond, plays]."""

    def __init__(self, X, sig, cond, idx):
        self.X, self.idx, self.n = X, np.asarray(idx), len(idx)
        self.sn, self.cn = list(sig), list(cond)
        self.SP = specs(self.sn)
        self.D = np.stack([sig[k][self.idx] for k in self.sn])            # [signals, days, times]
        self.C = np.stack([cond[k][self.idx] for k in self.cn])           # [conditions, days, times]
        self.exp = X["expiry"][self.idx]

    def masks(self, j):
        s = spec_signals(self.D[:, :, j], self.SP)
        c = self.C[:, :, j]
        pos = ((s == 1)[:, None, :] & c[None]).reshape(-1, self.n).astype(np.float32)
        neg = ((s == -1)[:, None, :] & c[None]).reshape(-1, self.n).astype(np.float32)
        pair = (c[:, None, :] & c[None]).reshape(-1, self.n).astype(np.float32)
        return pos, neg, pair

    def run(self, order=None):
        """order: for the luck check, which day's results each day gets."""
        nS, nC, T = len(self.SP), len(self.cn), len(TIMES)
        self.dir_n = np.zeros((T, 2, nS, nC, len(DIR_PLAYS)), np.float32)
        self.dir_sum, self.dir_t = self.dir_n.copy(), self.dir_n.copy()
        self.flat_n = np.zeros((T, nC, nC, len(FLAT_PLAYS)), np.float32)
        self.flat_sum, self.flat_t = self.flat_n.copy(), self.flat_n.copy()
        for j in range(T):
            pos, neg, pair = self.masks(j)
            d, f = outcomes(self.X, j)
            d, f = d[self.idx], f[self.idx]
            if order is not None:
                d, f = d[order], f[order]
            ok, v = (~np.isnan(d)).astype(np.float32), np.nan_to_num(d).astype(np.float32)
            for m, (a, b) in enumerate(((0, 1), (1, 0))):                 # follow: up -> side 0; fade: up -> side 1
                n = pos @ ok[:, a] + neg @ ok[:, b]
                tot = pos @ v[:, a] + neg @ v[:, b]
                sq = pos @ v[:, a] ** 2 + neg @ v[:, b] ** 2
                sh = (nS, nC, len(DIR_PLAYS))
                self.dir_n[j, m], self.dir_sum[j, m], self.dir_t[j, m] = n.reshape(sh), tot.reshape(sh), tvalue(tot, sq, self.n).reshape(sh)
            ok, v = (~np.isnan(f)).astype(np.float32), np.nan_to_num(f).astype(np.float32)
            sh = (nC, nC, len(FLAT_PLAYS))
            tot, sq = pair @ v, pair @ v ** 2
            self.flat_n[j], self.flat_sum[j], self.flat_t[j] = (pair @ ok).reshape(sh), tot.reshape(sh), tvalue(tot, sq, self.n).reshape(sh)
        return self

    def best(self):
        d = np.where(self.dir_n >= MIN_TRADES, self.dir_t, -9)
        f = np.where(self.flat_n >= MIN_TRADES, self.flat_t, -9)
        return float(d[..., :5].max()), float(d[..., 5:].max()), float(f.max())      # buying, spreads, selling both

    # one rule in detail
    def daily(self, key):
        """Per-day rupees of one rule (0 on days without a trade) and which days traded."""
        kind, j = key[0], key[1]
        d, f = outcomes(self.X, j)
        d, f = d[self.idx], f[self.idx]
        if kind == "dir":
            _, _, m, q, c, p = key
            s = spec_signals(self.D[:, :, j], [self.SP[q]])[0] * self.C[c, :, j]
            side = np.where(s == 1, m, 1 - m)
            v = np.where(s != 0, d[np.arange(self.n), side, p], np.nan)
        else:
            _, _, a, b, p = key
            v = np.where(self.C[a, :, j] & self.C[b, :, j], f[:, p], np.nan)
        return np.nan_to_num(v), ~np.isnan(v)

    def name(self, key):
        if key[0] == "dir":
            _, j, m, q, c, p = key
            return f"{TIMES[j]} {DIR_PLAYS[p]}: {'follow' if m == 0 else 'fade'} {spec_name(self.sn, self.SP[q])}" + ("" if self.cn[c] == "any day" else f" | {self.cn[c]}")
        _, j, a, b, p = key
        both = [self.cn[x] for x in dict.fromkeys((a, b)) if self.cn[x] != "any day"]
        return f"{TIMES[j]} {FLAT_PLAYS[p]}: " + (" + ".join(both) or "any day")


def stats(days, v, took):
    """Summary of one rule's daily results."""
    n = int(took.sum())
    months = {}
    for x, a in zip(days, v):
        months[x[:7]] = months.get(x[:7], 0.0) + float(a)
    sd = v.std(ddof=1)
    eq = np.cumsum(v)
    return dict(n=n, net=float(v.sum()), per_trade=float(v[took].mean()) if n else 0.0, won=float((v[took] > 0).mean()) if n else 0.0,
                t=float(v.mean() / sd * len(v) ** .5) if sd > 0 else 0.0, months_up=sum(a > 0 for a in months.values()), months=len(months),
                without_best5=float(np.sort(v)[:-5].sum()), worst_day=float(v.min()), fall=float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))


def shuffled(exp, seed):
    g, on = np.random.default_rng(seed), np.arange(len(exp))
    for grp in (np.nonzero(exp)[0], np.nonzero(~exp)[0]):
        on[grp] = g.permutation(grp)
    return on
