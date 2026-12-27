"""Three checks of hold.py: (1) one trade by hand from the raw rows, (2) sum of buy + sell = minus two rounds of costs, (3) NIFTY's own move."""
import numpy as np, json, hold as H
T, info = H.build(); g = [i for i in info if len(i) > 3]
for n in (20, 15, 10):
    a = T[("buy call+put", n, 0)]; s = T[("sell call+put", n, 0)]; print(n, "buy + sell, average:", round(np.mean([a[e] + s[e] for e in a])))
i = next(i for i in g if i[0] == "2025-06-26" and i[1] == 15); e = i[0]; k = round(i[5] / 100) * 100
print("by hand", e, "strike", k, "call", i[3], "put", i[4], "spot in", i[5], "| 15:10 on expiry day NIFTY", H.b.day(e).s[355], "call", H.close(e, k, 0), "put", H.close(e, k, 1), "| net buy both", round(T[("buy call+put", 15, 0)][e]), "gross", round((H.close(e, k, 0) + H.close(e, k, 1) - i[3] - i[4]) * 650))
for n in (20, 15, 10):
    mv = [(H.b.day(i[0]).s[355] / i[5] - 1) for i in g if i[1] == n]; prem = [(i[3] + i[4]) / i[5] for i in g if i[1] == n]
    print(f"{n} days: NIFTY moved {np.mean(np.abs(mv)):.2%} on average (up {np.mean(np.array(mv) > 0):.0%} of the time, mean {np.mean(mv):+.2%}); price of both options {np.mean(prem):.2%}")

if H.FARS:
    F = H.FARS; print("far exits:", len(F), "| steps beyond 500 points: median", np.median([f[0] for f in F]), "max", max(f[0] for f in F), "| price at 500 points: median", np.median([f[1] for f in F]), "-> estimate", round(np.median([f[2] for f in F]), 1))
    e = [np.exp(np.log(f[3]) + (np.log(f[3]) - np.log(f[4])) / f[6] * f[5]) / f[1] - 1 for f in F]
    print(f"straight line from 200 and 350 points out to 500 against the real price there: {np.median(e):+.1%} (half between {np.percentile(e, 25):+.1%} and {np.percentile(e, 75):+.1%})")
d = [(c, H.ROWS.get(tuple(c))) for c in json.load(open("hold_jobs.json")).get("check", [])]
for c, rows in d:
    if not rows: print("cross-check", c, "not here yet"); continue
    z = H.b.day(c[0]); sd = 0 if c[2] == "CALL" else 1; q = [(r[1], z.O[r[0], z.ki(r[7]), sd]) for r in rows if z.ki(r[7]) is not None]; q = [(x, y) for x, y in q if y == y]
    print("cross-check", c[0], c[2], "exp", z.exp, ":", len(q), "minutes, identical", sum(abs(x - y) < .051 for x, y in q))
