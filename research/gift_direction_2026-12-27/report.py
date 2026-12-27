"""Directions G1-G4 for every day (see run.py), what NIFTY did after them, and every strategy with and against them."""
import bisect, csv, gzip, pickle, random, statistics as st
from collections import defaultdict
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
R = pickle.load(open(B + "/data/server/history/gift_direction.pkl", "rb"))


def candles(name, folder, years):
    o = {}
    for y in years:
        for r in csv.DictReader(gzip.open(f"{B}/data/server/{folder}/{name}-1m-{y}.csv.gz", "rt")):
            o[int(r["ts"])] = (float(r["open"]), float(r["close"]))
    return o


NIFTY, GIFT = candles("nifty", "nifty", (2024, 2025, 2026)), candles("giftnifty", "index", (2024, 2025, 2026))
GT = sorted(GIFT)
ND = defaultdict(list)
for t in sorted(NIFTY): ND[t // 86400].append(t)
NDAYS = sorted(ND)
iso = lambda dn: __import__("datetime").date.fromordinal(719163 + dn).isoformat()
DN = {iso(dn): dn for dn in NDAYS}


def gift_at(dn, hh, mm):
    """GIFT Nifty's last price before hh:mm of that day (no candle in the 15 minutes before = unknown)."""
    t = dn * 86400 + hh * 3600 + mm * 60; i = bisect.bisect_left(GT, t) - 1
    return GIFT[GT[i]][1] if i >= 0 and t - GT[i] <= 900 else None


def nifty_at(dn, hh, mm):
    t = dn * 86400 + hh * 3600 + mm * 60; v = [x for x in ND[dn] if x < t]
    return NIFTY[v[-1]][1] if v else None


sign = lambda x: "UP" if x > 0 else "DOWN" if x < 0 else None
FACT = {}
ROLLS = []
for day in sorted(R):
    dn = DN.get(day)
    if dn is None: continue
    prev = NDAYS[NDAYS.index(dn) - 1]
    g0, g1 = gift_at(prev, 15, 30), gift_at(dn, 9, 10)
    pc, op, n930, cl = NIFTY[ND[prev][-1]][1], NIFTY[ND[dn][0]][0], nifty_at(dn, 9, 30), NIFTY[ND[dn][-1]][1]
    gm = (g1 / g0 - 1) * 100 if g0 and g1 else None
    # Dhan's GIFT Nifty series moves to the next month's contract after each monthly expiry: GIFT Nifty's premium over
    # NIFTY (same minute) is then about 0.5% higher the next morning. That jump is not a market move, so on those
    # mornings the overnight move is read from NIFTY's own opening gap.
    p0, p1 = (g / n - 1) * 100 if (g := gift_at(prev, 15, 25)) and (n := nifty_at(prev, 15, 25)) else None, (g / n - 1) * 100 if (g := gift_at(dn, 9, 20)) and (n := nifty_at(dn, 9, 20)) else None
    if gm is not None and p0 is not None and p1 is not None and p1 - p0 >= .3:
        ROLLS.append((day, p1 - p0, gm, (op / pc - 1) * 100)); gm = (op / pc - 1) * 100
    G1 = sign(gm) if gm is not None else None
    FACT[day] = dict(gm=gm, gap=(op / pc - 1) * 100, after=(cl / op - 1) * 100, after930=(cl / n930 - 1) * 100,
                     G1=G1, G2=G1 if gm is not None and abs(gm) >= .25 else None, G3=sign(op - pc),
                     G4=G1 if G1 and sign(n930 - pc) == G1 else None)
DAYS = sorted(FACT); YEARS = ("2025", "2026")
print(f"days: {len(DAYS)} ({DAYS[0]} to {DAYS[-1]}); GIFT Nifty unknown at 09:10 or at the previous 15:30 on {sum(1 for x in DAYS if FACT[x]['gm'] is None)}")

print(f"\n== 0. CONTRACT ROLL-OVERS: {len(ROLLS)} mornings where the GIFT Nifty series changed contract (premium jump); NIFTY's opening gap used ==")
for day, jump, raw, gap in ROLLS: print(f"  {day}: premium over NIFTY rose {jump:+.2f}% overnight; GIFT series {raw:+.2f}%, NIFTY gap {gap:+.2f}%")
print("\n== 1. DOES THE MORNING DIRECTION TELL WHERE NIFTY GOES AFTER THE OPEN? ==")
print("(move = NIFTY's 09:15 open to the close, counted in the direction's favour; a coin toss gives 50% and 0.00%)")
for rule, since in (("G1", "after"), ("G2", "after"), ("G3", "after"), ("G4", "after930")):
    for y in YEARS + ("both",):
        d = [x for x in DAYS if (y == "both" or x[:4] == y) and FACT[x][rule]]
        mv = [FACT[x][since] * (1 if FACT[x][rule] == "UP" else -1) for x in d]
        up = sum(1 for x in d if FACT[x][rule] == "UP")
        print(f"  {rule} {y:4s}: {len(d):3d} days ({up} up, {len(d) - up} down) | went on the same way {sum(m > 0 for m in mv) / len(mv):4.0%} | average {st.mean(mv):+.3f}% a day, t {st.mean(mv) / (st.pstdev(mv) / len(mv) ** .5):+.1f}")
both = [x for x in DAYS if FACT[x]["G1"] and FACT[x]["G3"]]
print(f"  GIFT Nifty direction (G1) = opening gap direction (G3) on {sum(FACT[x]['G1'] == FACT[x]['G3'] for x in both)} of {len(both)} days")
big = [x for x in DAYS if FACT[x]["gm"] is not None]
for lo, hi in ((0, .1), (.1, .25), (.25, .5), (.5, 9)):
    d = [x for x in big if lo <= abs(FACT[x]["gm"]) < hi]; mv = [FACT[x]["after"] * (1 if FACT[x]["gm"] > 0 else -1) for x in d]
    print(f"  GIFT move {lo:.2f}-{hi:.2f}%: {len(d):3d} days, same way {sum(m > 0 for m in mv) / len(mv):4.0%}, average {st.mean(mv):+.3f}%")

S = sorted({t["s"] for x in R for t in R[x]["all"]})


def day_net(day, s, choice, late=False):
    """one day's result of strategy s: 'all' as built, 'UP' call buys only, 'DOWN' put buys only, None no trades"""
    if choice is None: return 0.0, 0, 0
    key = "all" if choice == "all" else ("CE" if choice == "UP" else "PE") + ("0930" if late else "")
    v = [t["net"] for t in R[day][key] if t["s"] == s]
    return sum(v), len(v), sum(1 for n in v if n > 0)


def score(s, days, pick, late=False):
    """pick(day) -> 'all' / 'UP' / 'DOWN' / None. Returns trades, total, per trade, won, t on daily results (traded days)"""
    res = [day_net(x, s, pick(x), late) for x in days]; daily = [r[0] for r in res if r[1]]
    n = sum(r[1] for r in res); tot = sum(r[0] for r in res)
    t = st.mean(daily) / (st.pstdev(daily) / len(daily) ** .5) if len(daily) > 2 and st.pstdev(daily) else 0
    return n, tot, tot / n if n else 0, sum(r[2] for r in res) / n if n else 0, t


opp = {"UP": "DOWN", "DOWN": "UP", None: None}
fmt = lambda a: f"{a[0]:5d} {a[1] / 1000:+8.0f}k {a[2]:+7,.0f} {a[3]:4.0%} t{a[4]:+5.1f}"
random.seed(7); verdicts = {}
for rule in ("G1", "G2", "G3", "G4"):
    late = rule == "G4"
    print(f"\n== 2. {rule}: EVERY STRATEGY, 10 lots, after charges (trades, total, per trade, won, t by day) ==")
    for y in YEARS:
        D = [x for x in DAYS if x[:4] == y]
        print(f"-- {y} ({len(D)} days; direction given on {sum(1 for x in D if FACT[x][rule])}) --")
        print(f"{'':20s} | {'as built':^34s} | {'WITH the direction':^34s} | {'AGAINST it':^34s} | luck")
        for s in S:
            a = score(s, D, lambda x: "all"); w = score(s, D, lambda x: FACT[x][rule], late); g = score(s, D, lambda x: opp[FACT[x][rule]], late)
            labels = [FACT[x][rule] for x in D]; beat = 0
            for _ in range(2000 if rule == "G1" else 300):
                random.shuffle(labels); beat += sum(day_net(x, s, l, late)[0] for x, l in zip(D, labels)) >= w[1]
            p = beat / (2000 if rule == "G1" else 300); verdicts[(rule, s, y)] = (a, w, g, p)
            print(f"{s:20s} | {fmt(a)} | {fmt(w)} | {fmt(g)} | {p:4.0%}")
        tot = lambda i: sum(verdicts[(rule, s, y)][i][1] for s in S) / 1000
        print(f"{'ALL STRATEGIES':20s} | {tot(0):+14.0f}k {'':18s} | {tot(1):+14.0f}k {'':18s} | {tot(2):+14.0f}k")

print("\n== 3. PASS MARK (G1: profit in 2025 and 2026, t at least 2 over both years, beats 95% of random directions each year) ==")
for rule in ("G1", "G2", "G3", "G4"):
    ok = []
    for s in S:
        v5, v6 = verdicts[(rule, s, "2025")], verdicts[(rule, s, "2026")]
        t = score(s, DAYS, lambda x: FACT[x][rule], rule == "G4")[4]
        if v5[1][1] > 0 and v6[1][1] > 0 and t >= 2 and v5[3] <= .05 and v6[3] <= .05: ok.append(s)
        if rule == "G1": print(f"  {s:20s} 2025 {v5[1][1] / 1000:+7.0f}k  2026 {v6[1][1] / 1000:+7.0f}k  t both years {t:+5.1f}  luck {v5[3]:4.0%} / {v6[3]:4.0%}  {'PASS' if s in ok else 'no'}")
    print(f"  {rule}: passed {len(ok)} of {len(S)}: {', '.join(ok) or 'none'}")
better = sum(1 for s in S for y in YEARS if verdicts[('G1', s, y)][1][2] > verdicts[('G1', s, y)][2][2])
print(f"\nG1: 'with' did better per trade than 'against' in {better} of {len(S) * 2} strategy-years (a coin toss gives {len(S)})")

print("\n== 4. DECEMBER 2026 ALONE (3-24 Dec: the days the strategies were tuned on) ==")
D = [x for x in DAYS if x >= "2026-12-03"]
for s in S:
    a = score(s, D, lambda x: "all"); w = score(s, D, lambda x: FACT[x]["G1"]); g = score(s, D, lambda x: opp[FACT[x]["G1"]])
    print(f"{s:20s} | {fmt(a)} | {fmt(w)} | {fmt(g)}")
