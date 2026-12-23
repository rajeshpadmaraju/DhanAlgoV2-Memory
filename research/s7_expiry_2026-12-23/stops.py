"""S7 on the 50 expiry days of 2026 with other premium stops (S7 itself: 20%). Everything else unchanged; same data as s7_2026.py.
Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>"""
import os, sys, json, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import s7_2026 as M
from concurrent.futures import ProcessPoolExecutor
def job(a):
    day, stop = a; object.__setattr__(M.hist.cfg.S7_PARAMS, "sl_premium_pct", stop); return stop, day, M.one(day)[1]
if __name__ == "__main__":
    M.hist.context_days(); days = [x for x in M.hist.DAYS if x[:4] == "2026" and M.hist.EXP.get(x) == x]
    R = collections.defaultdict(dict)
    with ProcessPoolExecutor(8) as ex:
        for s, d, t in ex.map(job, [(d, s) for s in (.05, .10, .15, .20, .25, .30) for d in days]): R[s][d] = t
    assert round(sum(t["net"] for v in R[.20].values() for t in v)) == round(sum(t["net"] for v in json.load(open(H + "/trades_2026.json")).values() for t in v)), "20% must repeat the first test"
    print("stop  trades  won   net        days up  months up | hit the stop          other exits")
    for s, v in sorted(R.items()):
        T = [t for x in v.values() for t in x]; day = {d: sum(t["net"] for t in x) for d, x in v.items()}; mon = collections.Counter()
        for d, n in day.items(): mon[d[:7]] += n
        L = [t for t in T if t["why"] == "sl_premium"]
        print(f"{s:4.0%}  {len(T):5d}  {sum(t['net'] > 0 for t in T):3d}  {sum(day.values()):+10,.0f}  {sum(n > 0 for n in day.values()):3d}/50  {sum(n > 0 for n in mon.values()):3d}/12   | {len(L):3d} {sum(t['net'] for t in L):+10,.0f}   {len(T) - len(L):3d} {sum(t['net'] for t in T if t['why'] != 'sl_premium'):+10,.0f}")
    print("\n10% stop, month by month\nMonth    days up  trades won       net |  20% stop | best day         worst day")
    for m in sorted({d[:7] for d in days}):
        v = {d: x for d, x in R[.10].items() if d[:7] == m}; T = [t for x in v.values() for t in x]; day = {d: sum(t["net"] for t in x) for d, x in v.items()}
        b, w = max(day, key=day.get), min(day, key=day.get)
        print(f"{m}  {len(v):3d} {sum(n > 0 for n in day.values()):3d}  {len(T):5d} {sum(t['net'] > 0 for t in T):3d} {sum(day.values()):+10,.0f} | {sum(t['net'] for d, x in R[.20].items() if d[:7] == m for t in x):+9,.0f} | {b[8:]} {day[b]:+9,.0f}  {w[8:]} {day[w]:+9,.0f}")
    T = [t for x in R[.10].values() for t in x]; w = [t["net"] for t in T if t["net"] > 0]; l = [t["net"] for t in T if t["net"] <= 0]
    print(f"average win {sum(w) / len(w):+,.0f}, average loss {sum(l) / len(l):+,.0f}")
    L = [t for t in T if t["why"] == "sl_premium"]; print(f"10% stop really sold at {sum(t['xp'] / t['ep'] - 1 for t in L) / len(L):+.1%} on average, worst {min(t['xp'] / t['ep'] - 1 for t in L):+.1%}")
    A = {(t["day"], t["e"]): t for x in R[.20].values() for t in x}; cut = [(A[(t["day"], t["e"])], t) for t in L if (t["day"], t["e"]) in A and A[(t["day"], t["e"])]["net"] > 0]
    print(f"winners of the 20% version that the 10% stop sold at a loss: {len(cut)}, they made {sum(a['net'] for a, _ in cut):+,.0f} there and {sum(b['net'] for _, b in cut):+,.0f} here")
    json.dump(R[.10], open(H + "/trades_2026_stop10.json", "w"), indent=1)
