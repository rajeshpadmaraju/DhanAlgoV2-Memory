"""Report on engine.pkl (S18 as built, real engine) against near.pkl (the study's simulation, variant "base")."""
import pickle, os, sys, numpy as np, collections
H = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1] if len(sys.argv) > 1 else H
days, T = pickle.load(open(H + "/engine.pkl", "rb")); J, dte, N = pickle.load(open(S + "/near.pkl", "rb"))
TWO = ("2026-10-19", "2026-10-26"); sim = [t for t in N if t[0] == "base" and t[2] <= 1]
def line(name, v, by=None):
    v = np.array(v, float)
    if len(v) < 2: return print(f"{name:42} n {len(v)} net {v.sum():12,.0f}")
    d = collections.defaultdict(float)
    for a, b in zip(by, v): d[a] += b
    dd = sorted(d.values(), reverse=True); eq = np.cumsum(v); fall = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    t = v.mean() / (v.std(ddof=1) / len(v) ** .5)
    print(f"{name:42} n {len(v):4} won {np.mean(v > 0):4.0%} net {v.sum():12,.0f} avg {v.mean():8,.0f} t {t:5.2f} | w/o best 5 days {v.sum() - sum(dd[:5]):11,.0f} w/o best 10 {v.sum() - sum(dd[:10]):11,.0f} | worst {v.min():9,.0f} deepest fall {fall:10,.0f}")
A = [t for t in T if t["day"] not in TWO and t["day"] <= "2026-11-30"]
print("Days run:", len(days), days[0], days[-1], "| trades", len(T))
line("ENGINE  Jan 2022 - Nov 2026, two Oct days out", [t["net"] for t in A], [t["day"] for t in A])
B = [t for t in sim if t[1] not in TWO and t[1] <= "2026-11-30"]
line("STUDY   same period", [t[8] for t in B], [t[1] for t in B])
for y in range(2022, 2027):
    line(f"  engine {y}", [t["net"] for t in A if t["day"][:4] == str(y)], [t["day"] for t in A if t["day"][:4] == str(y)])
    line(f"  study  {y}", [t[8] for t in B if t[1][:4] == str(y)], [t[1] for t in B if t[1][:4] == str(y)])
for nm, f in (("expiry day", lambda t: t["dte"] == 0), ("day before", lambda t: t["dte"] == 1), ("since Tuesday expiry (Sep 2025)", lambda t: t["day"] >= "2025-09-01"), ("buy CE", lambda t: t["sig"].endswith("UP")), ("buy PE", lambda t: t["sig"].endswith("DOWN"))):
    line("  engine " + nm, [t["net"] for t in A if f(t)], [t["day"] for t in A if f(t)])
print("exit reasons:", dict(collections.Counter(t["reason"] for t in A)))
w = [t["net"] for t in A if t["net"] > 0]; l = [t["net"] for t in A if t["net"] <= 0]; print(f"average win {np.mean(w):,.0f}  average loss {np.mean(l):,.0f}  median trade {np.median([t['net'] for t in A]):,.0f}")
run = best = 0
for t in sorted(A, key=lambda t: (t["day"], t["entry"])):
    run = run + 1 if t["net"] <= 0 else 0; best = max(best, run)
print("longest losing run:", best)
# matched trades: same day, entry within 2 minutes
e = {}; [e.setdefault(t["day"], []).append(t) for t in A]; m = []; only_s = 0
for t in B:
    hm = 555 + t[3]; c = [q for q in e.get(t[1], []) if abs(int(q["entry"][:2]) * 60 + int(q["entry"][3:5]) - hm) <= 2 and (q["sig"].endswith("UP")) == (t[4] > 0)]
    if c: m.append((c[0]["net"], t[8]))
    else: only_s += 1
print(f"matched trades {len(m)} of study {len(B)} / engine {len(A)}; on matched: engine {sum(a for a, _ in m):,.0f} study {sum(b for _, b in m):,.0f} = {np.mean([a - b for a, b in m]):+,.0f} a trade; study-only {only_s}, engine-only {len(A) - len(m)}")
for nm, f in (("the two October days", lambda t: t["day"] in TWO), ("December 2026 (unseen)", lambda t: t["day"] >= "2026-12-01")):
    print(nm + ":"); [print(f"   {t['day']} {t['entry']}-{t['exit']} {t['sig'][13:]:5} {t['strike']:.0f} {t['p_in']:7.2f} -> {t['p_out']:7.2f} {t['reason']:11} {t['net']:10,.0f}") for t in T if f(t)]
