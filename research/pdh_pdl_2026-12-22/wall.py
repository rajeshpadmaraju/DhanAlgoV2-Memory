"""OI wall at each PDH/PDL touch (run.py's events), then the trades split by wall.

Wall side: touch from below (resistance) -> call OI on strikes above spot;
           touch from above (support)   -> put OI on strikes below spot  (as the engine's _identify_walls).
At the last 30 s snapshot before the touch:
  rank   = rank by OI (1 = biggest) of the best strike within 50 points of the level, among that side's strikes
  near   = that strike
  growth = its OI now / its OI 20 snapshots (about 10 minutes) earlier - 1
Versions: wall1 = rank 1, wall3 = rank <= 3, plus wall growing (> +2%) or falling (< -2%).
"""
import bisect, datetime as dt, json, os
from collections import defaultdict
from run import files

H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, "results.json")))
snaps = files("snapshots", ".jsonl")


def load(day):
    out = []
    with open(snaps[day]) as fh:
        for line in fh:
            j = json.loads(line)
            t = dt.datetime.fromisoformat(j["ts"])
            out.append((t.hour * 3600 + t.minute * 60 + t.second, j["spot"],
                        {int(p["strike"]): (p["ce_oi"] or 0, p["pe_oi"] or 0) for p in j["points"]}))
    return out


def sec(hms):
    h, m, s = map(int, hms.split(":")); return h * 3600 + m * 60 + s


feat = {}
cache = {}
for m in R["moves"]:
    day = m["day"]
    if day not in cache:
        cache[day] = load(day)
    S = cache[day]
    i = bisect.bisect_right([s for s, _, _ in S], sec(m["t"])) - 1
    _, spot, pts = S[i]
    col = 0 if m["side"] == "below" else 1  # CE above / PE below
    side = {k: v[col] for k, v in pts.items() if (k > spot if col == 0 else k < spot) and v[col] > 0}
    ranked = sorted(side, key=lambda k: -side[k])
    near = [k for k in side if abs(k - m["lvl"]) <= 50]
    if not near:
        feat[(day, m["level"])] = dict(rank=99, near=None, oi=0, growth=0.0, top=ranked[0], top_oi=side[ranked[0]]); continue
    best = min(near, key=lambda k: ranked.index(k))
    j = max(i - 20, 0)
    old = S[j][2].get(best, (0, 0))[col]
    feat[(day, m["level"])] = dict(rank=ranked.index(best) + 1, near=best, oi=side[best],
                                   growth=(side[best] / old - 1) if old else 0.0,
                                   top=ranked[0], top_oi=side[ranked[0]])

print("WALL AT EACH TOUCH (from below = call OI above spot; from above = put OI below spot)")
print(f"{'day':10} {'lvl':3} {'from':5} {'time':8} {'level':>8} {'wall strike':>11} {'rank':>4} {'OI':>9} {'10m chg':>8} {'biggest':>8} {'30m thru':>8}")
for m in R["moves"]:
    f = feat[(m["day"], m["level"])]
    print(f"{m['day']:10} {m['level']:3} {m['side']:5} {m['t']:8} {m['lvl']:8.0f} {str(f['near']):>11} {f['rank']:4} {f['oi']:9} {f['growth']*100:+7.1f}% {f['top']:8} {m['m30']:+8.1f}")

CONDS = {
    "any (no filter)": lambda f: True,
    "wall1 (biggest wall at level)": lambda f: f["rank"] == 1,
    "wall3 (top-3 wall at level)": lambda f: f["rank"] <= 3,
    "wall3 and growing": lambda f: f["rank"] <= 3 and f["growth"] > 0.02,
    "no wall3": lambda f: f["rank"] > 3,
    "wall3 and falling": lambda f: f["rank"] <= 3 and f["growth"] < -0.02,
    "no wall3 or falling": lambda f: f["rank"] > 3 or f["growth"] < -0.02,
}
print("\nTHROUGH THE LEVEL AFTER 15/30/60 MIN, by wall")
for name, c in CONDS.items():
    mv = [m for m in R["moves"] if c(feat[(m["day"], m["level"])])]
    if mv:
        print(f"  {name:30} n={len(mv):2}  " + "  ".join(
            f"{k}: thru {sum(m[k] > 0 for m in mv)}/{len(mv)} avg {sum(m[k] for m in mv)/len(mv):+6.1f}" for k in ("m15", "m30", "m60")))

print("\nOPTION TRADES by wall (5 lots, after charges)   n won net  | net without best trade")
g = defaultdict(list)
for r in R["rows"]:
    f = feat[(r["day"], r["level"])]
    for name, c in CONDS.items():
        if c(f):
            g[(r["kind"], name, r["entry"], r["rule"])].append(r["net"])
for kind, names in (("bounce", ["wall1 (biggest wall at level)", "wall3 (top-3 wall at level)", "wall3 and growing"]),
                    ("break", ["no wall3", "wall3 and falling", "no wall3 or falling"])):
    for name in names:
        for entry in ("touch", "confirm"):
            for rule in ("15m", "30m", "60m", "1515", "pts15/30", "pts20/40"):
                xs = g.get((kind, name, entry, rule), [])
                if xs:
                    rest = sum(sorted(xs)[:-1])
                    print(f"  {kind:6} {name:30} {entry:7} {rule:8} {len(xs):3} {sum(x > 0 for x in xs):3} {sum(xs):9.0f} | {rest:9.0f}")
json.dump({f"{k[0]}|{k[1]}": v for k, v in feat.items()}, open(os.path.join(H, "wall_features.json"), "w"), indent=1)
