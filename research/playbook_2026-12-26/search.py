"""Playbook study, step 3: find rules on 2026, measure luck, then look at the same rules on 2022-2025.

    python search.py        (run with the backend's .venv; about a minute)
"""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np
import rules as R

HERE = os.path.dirname(os.path.abspath(__file__))
SHUFFLES, TOP = 100, 12
_W = {}


def _luck(seed):
    S = _W["s"]
    return R.Search(S.X, _W["sig"], _W["cond"], S.idx).run(R.shuffled(S.exp, seed)).best()


def pick(S, t, n, total, family, days, taken=()):
    """The best rules of one family: 30+ trades, profit, 7+ months up, profit without the best 5 days; one per idea."""
    order = np.argsort(-np.where(n >= R.MIN_TRADES, t, -9), axis=None)
    out, seen = [], set(taken)
    for flat in order[:4000]:
        k = np.unravel_index(flat, t.shape)
        if t[k] < 1.5 or len(out) == TOP:
            break
        key = family(k)
        idea = key[2:5] if key[0] == "dir" else tuple(sorted(key[2:4]))
        if idea in seen:
            continue
        v, took = S.daily(key)
        s = R.stats(days, v, took)
        if s["net"] > 0 and s["months_up"] >= 7 and s["without_best5"] > 0:
            seen.add(idea)
            out.append((key, s))
    return out


def main():
    t0 = time.time()
    X = R.load()
    cuts = R.cuts_2026(X)
    sig, cond = R.facts(X, cuts)
    days = np.array(X["days"])
    year = np.array([x[:4] for x in days])
    P = {y: np.nonzero(year == y)[0] for y in ("2022", "2023", "2024", "2025", "2026")}
    old = np.nonzero(year < "2026")[0]
    S = R.Search(X, sig, cond, P["2026"]).run()
    O = R.Search(X, sig, cond, old).run()
    n_rules = int((S.dir_n >= R.MIN_TRADES).sum() + (S.flat_n >= R.MIN_TRADES).sum())
    print(f"2026: {S.n} days; rules with {R.MIN_TRADES}+ trades: {n_rules:,} ({time.time() - t0:.0f} s)", flush=True)
    _W.update(s=S, sig=sig, cond=cond)
    with ProcessPoolExecutor(10, mp_context=mp.get_context("fork")) as ex:
        L = np.array(list(ex.map(_luck, range(SHUFFLES))))
    bars = np.quantile(L, .95, axis=0)
    best = S.best()
    fam = ("buying an option", "spreads with a direction", "selling both sides")
    print(f"luck check, {SHUFFLES} shuffles ({time.time() - t0:.0f} s)")
    for a, b, c, m in zip(fam, best, bars, np.median(L, axis=0)):
        print(f"  {a:26} best t in 2026 {b:.2f} | luck gives {m:.2f} typically, 95% below {c:.2f} -> {'BEATS LUCK' if b > c else 'no better than luck'}")

    # Do 2026's rules work in the other years? All rules with 30+ trades in 2026 and 100+ in 2022-2025.
    print("\nDo rules that worked in 2026 work in 2022-2025?")
    for label, a_t, a_n, a_sum, b_n, b_sum in (("direction trades", S.dir_t, S.dir_n, S.dir_sum, O.dir_n, O.dir_sum), ("selling both sides", S.flat_t, S.flat_n, S.flat_sum, O.flat_n, O.flat_sum)):
        ok = (a_n >= R.MIN_TRADES) & (b_n >= 100)
        with np.errstate(invalid="ignore", divide="ignore"):
            pa, pb = a_sum / a_n, b_sum / b_n
        for lo, hi, text in ((2.5, 99, "t 2.5 or more in 2026"), (2.0, 2.5, "t 2.0-2.5"), (1.0, 2.0, "t 1.0-2.0"), (-1.0, 1.0, "t -1 to 1"), (-99, -2.0, "t under -2")):
            m = ok & (a_t >= lo) & (a_t < hi)
            if m.sum():
                print(f"  {label:18} {text:22} {int(m.sum()):7,} rules: 2026 {pa[m].mean():+7,.0f} a trade | 2022-2025 {pb[m].mean():+7,.0f} a trade, {(pb[m] > 0).mean():4.0%} of them profitable")

    out = dict(cuts=cuts, days_2026=int(S.n), rules=n_rules, luck={a: dict(best=b, bar=float(c)) for a, b, c in zip(fam, best, bars)}, finalists=[])
    picks = [("buying an option", pick(S, S.dir_t[..., :5], S.dir_n[..., :5], S.dir_sum[..., :5], lambda k: ("dir", *map(int, k)), days[P["2026"]])),
             ("spreads with a direction", pick(S, S.dir_t[..., 5:], S.dir_n[..., 5:], S.dir_sum[..., 5:], lambda k: ("dir", *map(int, k[:4]), int(k[4]) + 5), days[P["2026"]])),
             ("selling both sides", pick(S, S.flat_t, S.flat_n, S.flat_sum, lambda k: ("flat", *map(int, k)), days[P["2026"]]))]
    for family, rows in picks:
        print(f"\n== {family}: the best of 2026, and the same rule in the earlier years ==")
        for key, s in rows:
            line = f"{S.name(key)}\n     2026: {s['n']} trades, {s['won']:.0%} won, {s['net']:+,.0f}, t {s['t']:.2f}, {s['months_up']}/{s['months']} months up, without best 5 days {s['without_best5']:+,.0f}"
            years = {}
            for y in ("2022", "2023", "2024", "2025"):
                Y = R.Search(X, sig, cond, P[y])
                v, took = Y.daily(key)
                years[y] = R.stats(days[P[y]], v, took)
            v, took = O.daily(key)
            so = R.stats(days[old], v, took)
            up = sum(years[y]["net"] > 0 for y in years)
            verdict = "HOLDS" if up == 4 and so["t"] >= 2 else "PARTLY" if up >= 3 and so["net"] > 0 else "FAILS"
            print(f"{verdict:6} {line}\n     " + " | ".join(f"{y}: {years[y]['n']} trades {years[y]['net']:+,.0f}" for y in years) + f" | 2022-25 t {so['t']:.2f}")
            out["finalists"].append(dict(family=family, rule=S.name(key), key=list(key), y2026=s, years=years, old=so, verdict=verdict))
    json.dump(out, open(HERE + "/results_search.json", "w"), indent=1)
    print(f"\ndone in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
