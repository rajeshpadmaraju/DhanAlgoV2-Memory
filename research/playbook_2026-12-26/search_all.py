"""Playbook study, step 4: the same rules on all five years together (2022-2026), where luck has less room.

    python search_all.py     (backend's .venv; about a minute)

A rule is kept when it has 100+ trades, made money in at least 4 of the 5 years AND in 2026, and beats what the same
search finds when each day's results are swapped with another day's.
"""
import json, os, time
import numpy as np
import rules as R

HERE = os.path.dirname(os.path.abspath(__file__))
SHUFFLES, TOP, MIN_ALL = 40, 15, 100
YEARS = ("2022", "2023", "2024", "2025", "2026")
_W = {}


def _luck(seed):
    S = _W["s"]
    L = R.Search(S.X, _W["sig"], _W["cond"], S.idx).run(R.shuffled(S.exp, seed))
    d = np.where(L.dir_n >= MIN_ALL, L.dir_t, -9)
    f = np.where(L.flat_n >= MIN_ALL, L.flat_t, -9)
    return float(d[..., :5].max()), float(d[..., 5:].max()), float(f.max())


def main():
    t0 = time.time()
    X = R.load()
    sig, cond = R.facts(X, R.cuts_2026(X))
    days = np.array(X["days"])
    year = np.array([x[:4] for x in days])
    A = R.Search(X, sig, cond, np.arange(len(days))).run()
    Y = {y: R.Search(X, sig, cond, np.nonzero(year == y)[0]).run() for y in YEARS}
    up_d = sum((Y[y].dir_sum > 0).astype(np.int8) for y in YEARS)
    up_f = sum((Y[y].flat_sum > 0).astype(np.int8) for y in YEARS)
    ok_d = (A.dir_n >= MIN_ALL) & (up_d >= 4) & (Y["2026"].dir_sum > 0) & (Y["2026"].dir_n >= 10)
    ok_f = (A.flat_n >= MIN_ALL) & (up_f >= 4) & (Y["2026"].flat_sum > 0) & (Y["2026"].flat_n >= 10)
    print(f"{len(days)} days, {int((A.dir_n >= MIN_ALL).sum() + (A.flat_n >= MIN_ALL).sum()):,} rules with {MIN_ALL}+ trades ({time.time() - t0:.0f} s)", flush=True)
    _W.update(s=A, sig=sig, cond=cond)
    L = np.array([_luck(seed) for seed in range(SHUFFLES)])          # one after another: the sums already use every core
    bars, mid = np.quantile(L, .95, axis=0), np.median(L, axis=0)
    fams = [("buying an option", A.dir_t[..., :5], ok_d[..., :5], lambda k: ("dir", *map(int, k))),
            ("spreads with a direction", A.dir_t[..., 5:], ok_d[..., 5:], lambda k: ("dir", *map(int, k[:4]), int(k[4]) + 5)),
            ("selling both sides", A.flat_t, ok_f, lambda k: ("flat", *map(int, k)))]
    out = dict(luck={}, finalists=[])
    print(f"luck check, {SHUFFLES} shuffles ({time.time() - t0:.0f} s)")
    for (name, t, ok, _), bar, m in zip(fams, bars, mid):
        best = float(np.where(ok, t, -9).max())
        n_pass = int((ok & (t > bar)).sum())
        out["luck"][name] = dict(best=best, bar=float(bar), typical=float(m), beat=n_pass, kept=int(ok.sum()))
        print(f"  {name:26} {int(ok.sum()):6,} rules profitable in 4+ years and 2026 | best t {best:.2f} | luck: {m:.2f} typically, 95% below {bar:.2f} | {n_pass} rules beat luck")
    for (name, t, ok, family), bar in zip(fams, bars):
        print(f"\n== {name}: best over 2022-2026 ==")
        order = np.argsort(-np.where(ok, t, -9), axis=None)
        seen, shown = set(), 0
        for flat in order[:3000]:
            k = np.unravel_index(flat, t.shape)
            if not ok[k] or shown == TOP:
                break
            key = family(k)
            idea = key[2:5] if key[0] == "dir" else tuple(sorted(key[2:4]))
            if idea in seen:
                continue
            seen.add(idea)
            v, took = A.daily(key)
            s = R.stats(days, v, took)
            ys = {}
            for y in YEARS:
                m = year == y
                ys[y] = dict(n=int(took[m].sum()), net=float(v[m].sum()))
            tag = "BEATS LUCK" if s["t"] > bar else "not above luck"
            print(f"{tag:14} {A.name(key)}\n     all: {s['n']} trades, {s['won']:.0%} won, {s['per_trade']:+,.0f} a trade, t {s['t']:.2f}, worst day {s['worst_day']:+,.0f}, deepest fall {s['fall']:,.0f}\n     "
                  + " | ".join(f"{y}: {ys[y]['n']} {ys[y]['net']:+,.0f}" for y in YEARS))
            out["finalists"].append(dict(family=name, rule=A.name(key), key=list(key), all=s, years=ys, beats_luck=bool(s["t"] > bar)))
            shown += 1
    json.dump(out, open(HERE + "/results_search_all.json", "w"), indent=1)
    print(f"\ndone in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
