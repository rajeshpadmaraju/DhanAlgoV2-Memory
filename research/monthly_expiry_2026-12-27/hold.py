"""The NIFTY MONTHLY contract held for weeks: in at 09:21, 4 / 3 / 2 weeks (20 / 15 / 10 trading days) before its expiry; out 3, 2 or 1 week before expiry
(09:21) or on expiry day 15:10. 59 monthly expiries 2022-2026, 10 lots (650), all charges, 0.5% slippage a fill, no stop.
Prices: Dhan's 1-minute history of the monthly contract (data/server/history/monthly_hold/hold_rows.jsonl, not in git). On expiry day: the nearest-expiry history, a strike outside it = intrinsic value.
A strike more than 500 points from the money at an early exit is not served by Dhan. Its out-of-the-money side follows the curve of three real strikes
(200, 350 and 500 points away), the other side comes from put-call parity - counted as "far", an ESTIMATE. Exits on expiry day never need this."""
import json, os, sys, math, collections
os.environ["R_UNLOCK_2026"] = os.environ["FINDER_2026"] = "1"
import numpy as np
import hold_jobs as J, monthly as M
b = J.b; Q = b.QTY; OUT = M.OUT
ROWS = {tuple(r["call"]): r["rows"] for r in map(json.loads, open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/monthly_hold/hold_rows.jsonl"))}
def at(leg, ot, k):                                       # -> (price at 09:21, strike it belongs to)
    rows = ROWS.get((leg["day"], leg["code"], ot, leg["off"])) or []
    ok = [r for r in rows if 3 <= r[0] <= 40 and r[1] > 0 and (leg["edge"] or r[7] == k)]
    if not ok: return None
    r = min(ok, key=lambda r: abs(r[0] - 6)); return r[1], r[7], r[0], r[5]
def mark(p, m):                                           # call and put price of strike k, m trading days before expiry
    q = p["marks"].get(str(m))
    if not q: return None
    c, u = at(q["CE"], "CALL", p["k"]), at(q["PE"], "PUT", p["k"])
    if not c or not u: return None
    if not q["CE"]["edge"]: return c[0], u[0], False
    if c[1] != u[1]: return None
    diff = (c[1] - p["k"]) + c[0] - u[0]                  # call - put at strike k
    s = 1 if q["CE"]["off"] > 0 else -1; ot, ed = ("CALL", c) if s > 0 else ("PUT", u); steps = (p["k"] - c[1]) / 50 * s
    near = [at(dict(q["CE"], off=s * o), ot, None) for o in (7, 4)]                  # edge=True in the leg: any strike is accepted
    if not all(near): return None
    far = follow([ed[0], near[0][0], near[1][0]], [abs(ed[1] - x[1]) / 50 for x in near], steps)
    FARS.append((steps, ed[0], far, near[0][0], near[1][0], abs(ed[1] - near[0][1]) / 50, abs(near[0][1] - near[1][1]) / 50))
    return (diff + far, far, True) if s < 0 else (far, far - diff, True)
FARS = []; MODE = os.environ.get("FAR", "curve")
def follow(px, back, steps):
    """The price `steps` strikes beyond px[0], from the real prices px at 0, back[0] and back[1] steps nearer the money: the log price goes on as a
    curve through the three ("curve", never above the line), or as a straight line through the first two ("line"); "0" / "edge" = the extremes."""
    if MODE == "0": return 0.0
    if MODE == "edge": return px[0]
    y = np.log(px); line = min(0.0, (y[0] - y[1]) / back[0]); out = y[0] + line * steps
    if MODE == "curve": out = min(out, np.polyval(np.polyfit([0, -back[0], -back[1]], y, 2), steps))
    return float(np.exp(out))
def close(e, k, sd): return M.at_exit(b.day(e), k, sd)
CL = {x: J.C[x][~np.isnan(J.C[x][:, 3]), 3][-1] for x in J.C}; NAMES = sorted(CL)
def trend(x):                                             # yesterday's close against its 20-day average
    i = NAMES.index(x); return None if i < 20 else CL[NAMES[i - 1]] > np.mean([CL[y] for y in NAMES[i - 20:i]])
def build():
    T = collections.defaultdict(dict); info = []
    for p in json.load(open("hold_jobs.json"))["plan"]:
        e, n, k = p["exp"], p["n"], p["k"]; c, u = at(p["legs"]["CE"], "CALL", k), at(p["legs"]["PE"], "PUT", k)
        cw, uw = at(p["legs"]["CEw"], "CALL", k + J.WING), at(p["legs"]["PEw"], "PUT", k - J.WING)
        if not c or not u: info.append((e, n, "no entry price")); continue
        up = trend(p["day"]); exits = [(0, (close(e, k, 0), close(e, k, 1), False))] + [(m, mark(p, m)) for m in J.MARK if m < n]
        info.append((e, n, p["legs"]["CE"]["code"], c[0], u[0], p["spot"], c[2], u[2], c[3], u[3], {m: v for m, v in exits}))
        for m, v in exits:
            if not v: continue
            t = lambda name, legs: T[(name, n, m)].__setitem__(e, M.net(legs))
            t("buy call+put", [(1, c[0], v[0]), (1, u[0], v[1])]); t("sell call+put", [(-1, c[0], v[0]), (-1, u[0], v[1])])
            t("buy call", [(1, c[0], v[0])]); t("buy put", [(1, u[0], v[1])])
            if up is not None: t("buy with the 20-day trend", [(1, c[0], v[0]) if up else (1, u[0], v[1])])
            if m == 0 and cw and uw:
                w = [close(e, k + J.WING, 0), close(e, k - J.WING, 1)]
                t("sell call+put, buy 400 away", [(-1, c[0], v[0]), (-1, u[0], v[1]), (1, cw[0], w[0]), (1, uw[0], w[1])])
                t("sell only the 400-away call+put", [(-1, cw[0], w[0]), (-1, uw[0], w[1])])
    return T, info
def tstat(a): return a.mean() / (a.std(ddof=1) / len(a) ** .5)
if __name__ == "__main__":
    T, info = build(); good = [i for i in info if len(i) > 3]
    print(f"calls {len(ROWS)}, empty {sum(not v for v in ROWS.values())} | entries with prices {len(good)} of {len(info)} | early exits priced {sum(bool(v) for i in good for m, v in i[10].items() if m)} , of them far {sum(bool(v and v[2]) for i in good for m, v in i[10].items() if m)}")
    print("minutes away from 09:21 (entry): max", max(max(abs(i[6] - 6), abs(i[7] - 6)) for i in good), "| minute volume at entry, lots, median", np.median([min(i[8], i[9]) for i in good]) / 65)
    for n in J.ENTRY:
        for code in (1, 2):
            v = [(i[3] + i[4]) / i[5] / (n / 250) ** .5 / .8 for i in good if i[1] == n and i[2] == code]
            f = [(i[3] - i[4] + round(i[5] / 100) * 100) / i[5] - 1 for i in good if i[1] == n and i[2] == code]
            if v: print(f"  check {n} days before, expiryCode {code}: n {len(v)}, volatility in the price {np.median(v):.1%} (from {min(v):.1%} to {max(v):.1%}), future above NIFTY {np.median(f):+.2%}")
    keys = [k for k in sorted(T, key=lambda k: (k[0], -k[1], -k[2])) if len(T[k]) >= int(os.environ.get("MIN_N", 30))]
    print(f"\n{'trade':34s} in > out (weeks before expiry)")
    for key in keys:
        r = T[key]; a = np.array([r[e] for e in sorted(r)]); yr = " ".join(f"{sum(v for e, v in r.items() if e[:4] == y) / 1000:+6.0f}k" for y in ("2022", "2023", "2024", "2025", "2026"))
        print(f"{key[0]:34s} {key[1] // 5} > {key[2] // 5 or 'expiry'!s:6s} n{len(a):3d} won {np.mean(a > 0):4.0%} avg {a.mean():+8,.0f} t{tstat(a):+5.1f} worst {a.min():+10,.0f} | {yr} | without best 3: {np.sort(a)[:-3].sum() / 1000:+6.0f}k")
    ex = sorted({e for k in keys for e in T[k]}); X = np.array([[T[k].get(e, np.nan) for e in ex] for k in keys]); rng = np.random.default_rng(1)
    def ts(Z): n = (~np.isnan(Z)).sum(1); return np.nanmean(Z, 1) / (np.nanstd(Z, 1, ddof=1) / n ** .5)
    null = [np.nanmax(ts((X - np.nanmean(X, 1, keepdims=True)) * rng.choice([-1, 1], len(ex)))) for _ in range(2000)]
    print(f"\n{len(keys)} trades tried; best t {ts(X).max():.2f}; luck alone reaches {np.percentile(null, 95):.2f} in 1 of 20 tries (median {np.median(null):.2f})")
