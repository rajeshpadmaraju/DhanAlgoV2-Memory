"""Wall definition that ignores which side of the strike NIFTY is (fixed before looking at results, 22 Dec).

Strikes: every strike within 500 points of NIFTY (the history's ATM +-10 window; the recorded chain is cut to it),
both sides of the price. Call OI for a touch from below, put OI for a touch from above.
Wall at the level = a strike within 50 points of the level is among the 3 biggest by that OI.
Rule unchanged: wall -> BREAK, no wall -> BOUNCE. Recorded days (ticks, run.py's trades) and history (history.py's trades).
"""
import bisect, datetime as dt, json, os, pickle, sys
from collections import defaultdict
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/r_strategies_2026-12-16")
os.environ["R_UNLOCK_2026"] = "1"
from bench import day  # noqa: E402
from run import files  # noqa: E402

WIDTH, NEAR, TOP = 500, 50, 3


def rank(oi, spot, lvl):
    """oi: {strike: OI} of one type. Rank (1 = biggest) of the best strike within NEAR of lvl, strikes within WIDTH of spot."""
    oi = {k: v for k, v in oi.items() if abs(k - spot) <= WIDTH and v and v > 0}
    if not oi:
        return None
    ranked = sorted(oi, key=lambda k: -oi[k])
    near = [k for k in oi if abs(k - lvl) <= NEAR]
    return min(ranked.index(k) for k in near) + 1 if near else 99


# recorded days: last snapshot before the touch
R = json.load(open(f"{H}/results.json"))
snaps = files("snapshots", ".jsonl")
rec_rank, cache = {}, {}
for m in R["moves"]:
    if m["day"] not in cache:
        rows = []
        for line in open(snaps[m["day"]]):
            j = json.loads(line); t = dt.datetime.fromisoformat(j["ts"])
            rows.append((t.hour * 3600 + t.minute * 60 + t.second, j["spot"],
                         {int(p["strike"]): (p["ce_oi"], p["pe_oi"]) for p in j["points"]}))
        cache[m["day"]] = rows
    S = cache[m["day"]]
    h, mi, s = map(int, m["t"].split(":"))
    i = bisect.bisect_right([x[0] for x in S], h * 3600 + mi * 60 + s) - 1
    col = 0 if m["side"] == "below" else 1
    rec_rank[(m["day"], m["level"])] = rank({k: v[col] for k, v in S[i][2].items()}, S[i][1], m["lvl"])

# history: OI at the minute before the touch
HR = pickle.load(open(f"{H}/history_rows.pkl", "rb"))
his_rank = {}
for r in HR:
    key = (r["day"], r["level"])
    if key in his_rank:
        continue
    z = day(r["day"]); t = r["t"] - 1; col = 0 if r["side"] == "below" else 1
    oi = {float(k): z.OI[t, i, col] for i, k in enumerate(z.K) if not np.isnan(z.OI[t, i, col])}
    his_rank[key] = rank(oi, z.s[t], r["lvl"])

print("Wall rank at each recorded touch: new definition (ticks / history) ; old definition was in wall.py")
for m in R["moves"]:
    k = (m["day"], m["level"])
    print(f"  {m['day']} {m['level']} {m['side']:5} {m['t']}  ticks {rec_rank[k]}  history {his_rank.get(k)}  30m {m['m30']:+.1f}")


def period(x):
    if x < "2026-01-01": return "2025"
    if x < "2026-12-01": return "2026 Jan-Nov"
    return "2026 Dec 1-15"


print("\nNIFTY after the touch, history (+ = through the level)")
T = {(r["day"], r["level"]): r for r in HR if r["kind"] == "bounce" and r["rule"] == "60m"}
for per in ("2025", "2026 Jan-Nov", "2026 Dec 1-15"):
    for wname, f in (("wall", lambda k: his_rank[k] is not None and his_rank[k] <= TOP), ("no wall", lambda k: his_rank[k] is None or his_rank[k] > TOP)):
        xs = [r for k, r in T.items() if period(r["day"]) == per and f(k)]
        if xs:
            print(f"  {per:14} {wname:8} n {len(xs):3}  " + "  ".join(
                f"{q}m thru {np.mean([r[f'm{q}'] > 0 for r in xs]):4.0%} avg {np.mean([r[f'm{q}'] for r in xs]):+6.1f}" for q in (15, 30, 60)))


def pick(rk, kind, usual=False):
    wall = rk is not None and rk <= TOP
    want = ("bounce" if wall else "break") if usual else ("break" if wall else "bounce")
    return kind == want


def line(label, xs):
    xs = sorted(xs)
    return f"  {label:44} {len(xs):4} {np.mean(np.array(xs) > 0):5.0%} {sum(xs):10.0f} {np.mean(xs):8.0f} {sum(xs[:-2]):10.0f}"


print(f"\nOPTION TRADES, 5 lots, after charges\n  {'':44} {'n':>4} {'won':>5} {'net':>10} {'/trade':>8} {'w/o best 2':>10}")
for usual, name in ((False, "WALL RULE (wall->break, else bounce)"), (True, "usual (wall->bounce, else break)")):
    print(name)
    for rule in ("15m", "30m", "60m", "1515", "pts15/30", "pts20/40"):
        rec = [r["net"] for r in R["rows"] if r["entry"] == "touch" and r["rule"] == rule and pick(rec_rank[(r["day"], r["level"])], r["kind"], usual)]
        print(line(f"recorded 3-21 Dec  {rule}", rec))
        for per in ("2025", "2026 Jan-Nov", "2026 Dec 1-15"):
            xs = [r["net"] for r in HR if r["rule"] == rule and period(r["day"]) == per and pick(his_rank[(r["day"], r["level"])], r["kind"], usual)]
            print(line(f"history {per:14} {rule}", xs))
    print()
