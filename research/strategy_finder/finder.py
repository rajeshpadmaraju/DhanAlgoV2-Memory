"""Strategy finder. Finds rules on 2025, checks at most five of them on January-November 2026, replays them on December.

    python finder.py find     [idea]   search 2025, measure luck on shuffled days, save finalists-<idea>.json
    python finder.py check    [idea]   the finalists only, on 2026 (every opening is logged in opened_2026.log)
    python finder.py recorded [idea]   the finalists on our recorded days (ticks, bid/ask)
    python finder.py report   [idea]   writes memory/<idea>-finder-2026-12.md

idea = a file in ideas/ (default: bollinger). Run with the backend's .venv.
"""
import importlib, itertools, json, os, pickle, sys, time, datetime as dt
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D          # noqa: E402
import simulate as S      # noqa: E402

FIND = ("2025-01-01", "2025-12-31")
CHECK = ("2026-01-01", "2026-11-30")
WARM = {"2025": "2024-12-01", "2026": "2025-12-01"}       # candles before the period, for the bands and averages only
SHUFFLES, FINALISTS, PER_SIGNAL = 200, 5, 2
MIN_TRADES, MIN_T, MIN_MONTHS, MIN_T_2026 = 40, 2.0, 7, 2.3
CPU = 12


# ── A period: candles, indicators, option reads and the price of every trade ─────────────────────────
def _day_job(a):
    x, c, mids = a
    z = D.bench.Day(x)
    s = c.copy()
    out = S.price_day(S.history_prices(z, s), s, mids)
    out["flow"], out["wall"], out["skew"] = D.option_reads(z, s)
    out["expiry"] = z.exp == x
    return out


def ffill(v):
    v = v.copy()
    for m in range(1, len(v)):
        if np.isnan(v[m]):
            v[m] = v[m - 1]
    return v


def spread(k, values, n_days, first_day, none=np.nan):
    """Candle values -> [day, minute]: the value of the last finished candle of the DAY OR BEFORE (as on the chart)."""
    out = np.full((n_days, 375), none, dtype=float)
    pos = k["day"] * 375 + k["end"]
    grid = (np.arange(n_days) + first_day)[:, None] * 375 + np.arange(375)[None, :]
    i = np.searchsorted(pos, grid.ravel(), side="right") - 1
    ok = i >= 0
    flat = out.ravel()
    flat[ok] = np.asarray(values, float)[i[ok]]
    return flat.reshape(n_days, 375)


def frame(first, last, warm, keep, idea=None):
    """Candles and indicators of a period. keep(day) = is it traded. An idea with prepare() adds its own arrays."""
    P = D.Period()
    C = D.nifty(warm, last)
    names = list(C)
    P.all_days, P.candles = names, {tf: D.candles(C, tf) for tf in D.TFS}
    full = [i for i, x in enumerate(names) if x >= first and keep(x) and (~np.isnan(C[x][:, 3])).sum() >= 300]
    P.index, P.days = np.array(full), [names[i] for i in full]
    P.close = np.array([ffill(C[x][:, 3]) for x in P.days])
    n, base = len(names), 0

    def per_minute(tf, v):
        return spread(P.candles[tf], v, n, base)[P.index]
    k5 = P.candles[5]
    a, b = D.ema(k5["c"], 20), D.ema(k5["c"], 50)
    P.trend = np.nan_to_num(per_minute(5, np.sign(a - b)))
    P.adx = per_minute(5, D.adx(k5["h"], k5["l"], k5["c"]))
    r = D.rsi(k5["c"])
    with np.errstate(invalid="ignore"):
        ext = (r <= 30) | (r >= 70)
    ext = ext | np.r_[False, ext[:-1]] | np.r_[False, False, ext[:-2]]              # on any of the last 3 candles
    P.rsi_extreme = per_minute(5, ext) == 1
    P.minute = np.tile(np.arange(375), (len(P.days), 1))
    P.mid_sign = {tf: np.nan_to_num(per_minute(tf, np.sign(P.candles[tf]["c"] - D.sma(P.candles[tf]["c"], 20)))) for tf in D.TFS}
    if hasattr(idea, "prepare"):
        idea.prepare(P, C, per_minute)                    # may add its own exit lines to P.mid_sign
    return P


def attach(P, rows):
    """Day results -> arrays of the whole period."""
    st = lambda f: np.array([f(r) for r in rows])                                    # noqa: E731
    P.flow, P.wall, P.skew, P.expiry = st(lambda r: r["flow"]), st(lambda r: r["wall"]), st(lambda r: r["skew"]), st(lambda r: r["expiry"])
    P.bi, P.si = st(lambda r: r["bi"]), st(lambda r: r["si"])
    P.bo = {e: st(lambda r: r["bo"][e]) for e in rows[0]["bo"]}
    P.bx = {e: st(lambda r: r["bx"][e]) for e in rows[0]["bx"]}
    P.so = {e: st(lambda r: r["so"][e]) for e in rows[0]["so"]}
    P.sx = {e: st(lambda r: r["sx"][e]) for e in rows[0]["sx"]}
    price(P, S.SLIP)
    return P


def mids(P, i):
    return {k: v[i] for k, v in P.mid_sign.items()}


def price(P, slip):
    """Net rupees of every possible trade at this slippage."""
    P.bnet = {e: S.net_buy(P.bi, v, slip) for e, v in P.bo.items()}
    P.snet = {e: S.net_straddle(P.si, v, slip) for e, v in P.so.items()}


def load(first, last, idea=None):
    """An idea with prepare() (its own arrays and exit lines) gets its own cache file."""
    if last >= "2026" and not os.environ.get("FINDER_2026"):
        raise RuntimeError("2026 is closed: only `check` opens it")
    os.makedirs(D.CACHE, exist_ok=True)
    own = hasattr(idea, "prepare")
    f = f"{D.CACHE}/{first}_{last}{'-' + idea.NAME if own else ''}.pkl"
    if os.path.exists(f):
        return pickle.load(open(f, "rb"))
    have = set(D.bench.ALL)
    P = frame(first, last, WARM[first[:4]], lambda x: x in have, idea if own else None)
    D.bench.pmap(D.bench.build, P.days)
    rows = D.bench.pmap(_day_job, [(x, P.close[i], mids(P, i)) for i, x in enumerate(P.days)])
    attach(P, rows)
    finish(P, idea)
    pickle.dump(P, open(f, "wb"))
    return P


def finish(P, idea):
    """The idea's own exits made from the priced ones (e.g. one line for calls, another for puts)."""
    if hasattr(idea, "compose"):
        idea.compose(P)
        price(P, S.SLIP)
    P.mid_key = getattr(idea, "mid_key", None)


def skew_cut(P):
    v = P.skew[:, S.FIRST:S.LAST + 1]
    return [float(q) for q in np.nanquantile(v, (1 / 3, 2 / 3))]


# ── Signals as lists of points ───────────────────────────────────────────────
def points(idea, P, setting):
    """(day, minute, side) of every signal inside trading hours; side 0 = call, 1 = put (selling: 0)."""
    k = P.candles[setting[1]]
    sg = idea.signal(setting, k, P) if hasattr(idea, "prepare") else idea.signal(setting, k)
    where = np.full(len(P.all_days), -1)
    where[P.index] = np.arange(len(P.index))
    d, t = where[k["day"]], k["end"]
    ok = (sg != 0) & (d >= 0) & (t >= S.FIRST) & (t <= S.LAST)
    return d[ok], t[ok], (sg[ok] < 0).astype(int)


def allowed(idea, P):
    with np.errstate(invalid="ignore"):
        return {n: np.stack([np.broadcast_to(a, P.minute.shape) for a in f(P)], -1) for n, f in idea.PARTNERS.items()}


def outcome(P, setting, sells, exit_, d, t, side, on):
    """(net, exit minute) of each point, priced on day on[d] (on = the days themselves, or shuffled ones)."""
    pd = on[d]
    if sells:
        net, x = P.snet[exit_][pd, t], P.sx[exit_][pd, t]
    else:
        own = getattr(P, "mid_key", None)
        e = (own(setting) if own else f"mid{setting[1]}") if exit_ == "mid" else exit_
        net, x = P.bnet[e][pd, t, side], P.bx[e][pd, t, side]
    return np.where(P.expiry[pd] & (t + 1 >= S.EXPIRY_BLOCK), np.nan, net), x


def trades(P, d, t, net, x, mask=None):
    if mask is not None:
        i = np.nonzero(mask)[0]
        d, t, net, x = d[i], t[i], net[i], x[i]
    else:
        i = np.arange(len(d))
    return i[S.replay(d.tolist(), t.tolist(), net.tolist(), x.tolist())]


def tvalue(P, d, net):
    """t of the daily results over every trading day of the period (days without a trade count as 0)."""
    v = np.bincount(d, net, len(P.days))
    sd = v.std(ddof=1)
    return float(v.mean() / sd * len(v) ** .5) if sd > 0 else 0.0


def stats(P, d, net):
    n = len(P.days)
    v = np.bincount(d, net, n) if len(d) else np.zeros(n)
    months = {}
    for x, a in zip(P.days, v):
        months[x[:7]] = months.get(x[:7], 0.0) + float(a)
    eq = np.cumsum(v)
    return dict(n=int(len(d)), net=float(v.sum()), per_trade=float(net.mean()) if len(d) else 0.0,
                won=float((net > 0).mean()) if len(d) else 0.0, t=tvalue(P, d, net) if len(d) else 0.0,
                without_best5=float(np.sort(v)[:-5].sum()), months=months, months_up=sum(a > 0 for a in months.values()),
                worst_day=float(v.min()), fall=float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))


# ── The search ───────────────────────────────────────────────────────────────
def search(idea, P, on=None, pts=None, allow=None):
    """Every signal alone and with one partner; two partners only when each of them made the average trade better by
    itself. Returns {(setting, partners, exit): (trades, net, average trade, t)}."""
    on = np.arange(len(P.days)) if on is None else on
    allow = allow or allowed(idea, P)
    out = {}
    for st in idea.SETTINGS:
        sells = st[0] in idea.SELL
        d, t, side = pts[st] if pts else points(idea, P, st)
        if not len(d):
            continue
        M = {p: allow[p][d, t, side] for p in idea.partners_for(st)}
        for ex in (S.SELL_EXITS if sells else S.BUY_EXITS):
            net, x = outcome(P, st, sells, ex, d, t, side, on)

            def run(ps):
                m = None
                for p in ps:
                    m = M[p] if m is None else m & M[p]
                i = trades(P, d, t, net, x, m)
                if len(i) < 2:
                    return None
                r = out[(st, ps, ex)] = (len(i), float(net[i].sum()), float(net[i].mean()), tvalue(P, d[i], net[i]))
                return r
            alone = run(())
            if alone is None:
                continue
            good = [p for p in M if (r := run((p,))) and r[0] >= MIN_TRADES and r[2] > alone[2]]
            for a, b in itertools.combinations(good, 2):
                run((a, b))
    return out


def best_t(res):
    return max((r[3] for r in res.values() if r[0] >= MIN_TRADES), default=0.0)


def shuffled_days(P, seed):
    """Another day for each day; expiry days change places with expiry days only."""
    g, on = np.random.default_rng(seed), np.arange(len(P.days))
    for grp in (np.nonzero(P.expiry)[0], np.nonzero(~P.expiry)[0]):
        on[grp] = g.permutation(grp)
    return on


_W = {}


def _shuffle_job(seed):
    idea, P, pts, allow = _W["a"]
    r = search(idea, P, shuffled_days(P, seed), pts, allow)
    sell = {k: v for k, v in r.items() if k[0][0] in idea.SELL}
    buy = {k: v for k, v in r.items() if k[0][0] not in idea.SELL}
    return best_t(r), best_t(buy), best_t(sell)


def luck(idea, P, pts, allow, n):
    _W["a"] = (idea, P, pts, allow)
    with ProcessPoolExecutor(CPU, mp_context=mp.get_context("fork")) as ex:
        return np.array(list(ex.map(_shuffle_job, range(n))))


def detail(idea, P, setting, partners, exit_, allow=None):
    """The trades of one rule: (stats, day, minute, side, net, exit minute)."""
    allow = allow or allowed(idea, P)
    sells = setting[0] in idea.SELL
    d, t, side = points(idea, P, setting)
    m = np.ones(len(d), bool)
    for p in partners:
        m &= allow[p][d, t, side]
    net, x = outcome(P, setting, sells, exit_, d, t, side, np.arange(len(P.days)))
    i = trades(P, d, t, net, x, m)
    return stats(P, d[i], net[i]), d[i], t[i], side[i], net[i], x[i]


def without_bands(idea, P, setting, partners, exit_, allow=None):
    """The control: the same partners, exit and candle size, a trade at any candle's close, no bands. The side comes from
    the partners when they have one; otherwise the average of always buying the call and always buying the put."""
    allow = allow or allowed(idea, P)
    sells = setting[0] in idea.SELL
    k = P.candles[setting[1]]
    where = np.full(len(P.all_days), -1)
    where[P.index] = np.arange(len(P.index))
    d0, t0 = where[k["day"]], k["end"]
    ok = (d0 >= 0) & (t0 >= S.FIRST) & (t0 <= S.LAST)
    d0, t0 = d0[ok], t0[ok]

    def run(d, t, side):
        m = np.ones(len(d), bool)
        for p in partners:
            m &= allow[p][d, t, side]
        net, x = outcome(P, setting, sells, exit_, d, t, side, np.arange(len(P.days)))
        i = trades(P, d, t, net, x, m)
        return len(i), float(net[i].sum()), float(net[i].mean()) if len(i) else 0.0
    if sells:
        r = run(d0, t0, np.zeros(len(d0), int))
    elif any(p in idea.DIRECTION for p in partners):
        d, t, side = np.repeat(d0, 2), np.repeat(t0, 2), np.tile([0, 1], len(d0))
        r = run(d, t, side)
    else:
        a, b = (run(d0, t0, np.full(len(d0), s)) for s in (0, 1))
        r = (a[0] + b[0], a[1] + b[1], (a[1] + b[1]) / max(a[0] + b[0], 1))
    return dict(n=r[0], net=r[1], per_trade=r[2])


def rule_name(idea, setting, partners, exit_):
    sells = setting[0] in idea.SELL
    e = {"mid": getattr(idea, "MID_EXIT", "exit at the middle band"), "trail20": "20% trailing stop", "1510": "hold to 15:10", "30m": "hold 30 min", "60m": "hold 60 min"}[exit_]
    return ("SELL straddle: " if sells else "BUY: ") + idea.label(setting) + "".join(f" + {p}" for p in partners) + f"; {e}"


def adds(idea):
    return f"{getattr(idea, 'WORD', 'bands')} add something"


def conditions_2025(idea, P, key, s, allow, bar):
    st, ps, ex = key
    near = [detail(idea, P, n, ps, ex, allow)[0]["net"] for n in idea.neighbours(st)]
    w = without_bands(idea, P, st, ps, ex, allow)
    c = {"40+ trades": s["n"] >= MIN_TRADES, "t 2.0 or more": s["t"] >= MIN_T, "7+ months up": s["months_up"] >= MIN_MONTHS,
         "profit without best 5 days": s["net"] > 0 and s["without_best5"] > 0,
         "similar settings profitable": sum(v > 0 for v in near) * 2 > len(near)}
    return c, near, w, {"beats luck": s["t"] > bar, adds(idea): s["per_trade"] > w["per_trade"]}


def find(idea, shuffles=SHUFFLES, P=None, save=True):
    t0 = time.time()
    P = P or load(*FIND, idea)
    P.mid_key = getattr(idea, "mid_key", None)
    P.skew_cut = skew_cut(P)
    allow = allowed(idea, P)
    pts = {st: points(idea, P, st) for st in idea.SETTINGS}
    print(f"2025: {len(P.days)} days, {int(P.expiry.sum())} expiry days ({time.time() - t0:.0f} s)", flush=True)
    res = search(idea, P, None, pts, allow)
    print(f"{len(res)} combinations with trades ({time.time() - t0:.0f} s)", flush=True)
    L = luck(idea, P, pts, allow, shuffles)
    bar = float(np.quantile(L[:, 0], .95))
    print(f"shuffled days: best t of a search is {np.median(L[:, 0]):.2f} typically, 95% are below {bar:.2f} ({time.time() - t0:.0f} s)", flush=True)
    ranked = sorted((k for k, r in res.items() if r[0] >= MIN_TRADES), key=lambda k: -res[k][3])
    full = []
    for k in ranked[:400]:
        s = detail(idea, P, *k, allow)[0]
        c, near, w, more = conditions_2025(idea, P, k, s, allow, bar)
        full.append((k, s, c, near, w, more))
    full.sort(key=lambda r: (-(all(r[2].values()) and r[5][adds(idea)]), -r[1]["t"]))   # those that meet the 2025 conditions first
    out, count, seen = [], {}, set()
    for k, s, c, near, w, more in full:
        same = (k[0][0], k[1])
        if count.get(k[0][0], 0) >= PER_SIGNAL or same in seen or s["net"] <= 0:
            continue
        seen.add(same)
        count[k[0][0]] = count.get(k[0][0], 0) + 1
        out.append(dict(rule=rule_name(idea, *k), setting=list(k[0]), partners=list(k[1]), exit=k[2], y2025=s, conditions={**c, **more},
                        neighbours=near, control_2025=w, seen_2026=[idea.SEEN_2026[p] for p in k[1] if p in idea.SEEN_2026]))
        if len(out) == FINALISTS:
            break
    r = dict(idea=idea.NAME, days_2025=len(P.days), combinations=len(res), with_40=len(ranked),
             profitable=sum(res[k][1] > 0 for k in ranked), t2=sum(res[k][3] >= 2 for k in ranked),
             met_all=sum(all(x[2].values()) and x[5][adds(idea)] for x in full), shuffles=shuffles, luck_bar=bar, luck_median=float(np.median(L[:, 0])),
             luck_buy=float(np.quantile(L[:, 1], .95)), luck_sell=float(np.quantile(L[:, 2], .95)),
             best_buy=best_t({k: v for k, v in res.items() if k[0][0] not in idea.SELL}),
             best_sell=best_t({k: v for k, v in res.items() if k[0][0] in idea.SELL}), skew_cut=P.skew_cut,
             by_signal={s: dict(tried=len(v := [res[k] for k in ranked if k[0][0] == s]), profitable=sum(x[1] > 0 for x in v),
                                average=float(np.mean([x[2] for x in v])) if v else 0.0,
                                alone=float(np.mean([res[k][2] for k in ranked if k[0][0] == s and not k[1]] or [0])))
                        for s in dict.fromkeys(x[0] for x in idea.SETTINGS)}, finalists=out)
    if save:
        json.dump(r, open(f"{HERE}/finalists-{idea.NAME}.json", "w"), indent=1)
    show(r)
    print(f"done in {time.time() - t0:.0f} s")
    return r


def show(r):
    word = "AVWAP lines" if r["idea"] == "avwap" else "bands"
    print(f"\n{r['with_40']} combinations with 40+ trades: {r['profitable']} profitable, {r['t2']} with t 2 or more; "
          f"{r['met_all']} meet the 2025 conditions before the luck check")
    for s, v in r["by_signal"].items():
        print(f"  {s:18} {v['tried']:4} tried, {v['profitable']:4} profitable, average trade {v['average']:+7.0f}, without partner {v['alone']:+7.0f}")
    for i, f in enumerate(r["finalists"], 1):
        s = f["y2025"]
        print(f"\n{i}. {f['rule']}\n   2025: {s['n']} trades, {s['won']:.0%} won, net {s['net']:+,.0f}, t {s['t']:.2f}, months up {s['months_up']}, "
              f"without best 5 days {s['without_best5']:+,.0f}, deepest fall {s['fall']:,.0f}; without the {word} {f['control_2025']['per_trade']:+,.0f} a trade "
              f"(rule {s['per_trade']:+,.0f})\n   missed: {', '.join(k for k, v in f['conditions'].items() if not v) or 'nothing'}")


# ── 2026 ─────────────────────────────────────────────────────────────────────
def check(idea):
    f = f"{HERE}/finalists-{idea.NAME}.json"
    r = json.load(open(f))
    with open(f"{HERE}/opened_2026.log", "a") as log:
        log.write(f"{dt.datetime.now():%Y-%m-%d %H:%M} {idea.NAME}: " + " | ".join(x["rule"] for x in r["finalists"]) + "\n")
    os.environ["FINDER_2026"] = os.environ["R_UNLOCK_2026"] = "1"
    P = load(*CHECK, idea)
    P.mid_key = getattr(idea, "mid_key", None)
    P.skew_cut = r["skew_cut"]
    allow = allowed(idea, P)
    r["days_2026"] = len(P.days)
    for x in r["finalists"]:
        key = (tuple(x["setting"]), tuple(x["partners"]), x["exit"])
        price(P, S.SLIP)
        s, d, t, side, net, ex = detail(idea, P, *key, allow)
        w = without_bands(idea, P, *key, allow)
        price(P, 2 * S.SLIP)
        twice = detail(idea, P, *key, allow)[0]
        x.update(y2026=s, control_2026=w, double_slippage_2026=twice["net"])
        x["conditions_2026"] = {"t 2.3 or more": s["net"] > 0 and s["t"] >= MIN_T_2026, "profit without best 5 days": s["without_best5"] > 0,
                                "profit at double slippage": twice["net"] > 0, adds(idea): s["per_trade"] > w["per_trade"]}
        x["verdict"] = ("FAIL" if s["net"] <= 0 or x["y2025"]["net"] <= 0 else
                        "PASS" if all(x["conditions"].values()) and all(x["conditions_2026"].values()) else "WATCH")
        print(f"{x['verdict']:5} {x['rule']}\n      2026: {s['n']} trades, {s['won']:.0%} won, net {s['net']:+,.0f}, t {s['t']:.2f}, months up {s['months_up']}, "
              f"without best 5 days {s['without_best5']:+,.0f}, double slippage {twice['net']:+,.0f}, without the bands {w['per_trade']:+,.0f} a trade (rule {s['per_trade']:+,.0f})")
    json.dump(r, open(f"{HERE}/results-{idea.NAME}.json", "w"), indent=1)
    return r


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    idea = importlib.import_module("ideas." + (sys.argv[2] if len(sys.argv) > 2 else "bollinger"))
    if what == "find":
        find(idea)
    elif what == "check":
        check(idea)
    elif what == "recorded":
        importlib.import_module("recorded").main(idea)
    elif what == "report":
        importlib.import_module("report").main(idea)
    else:
        sys.exit(__doc__)
