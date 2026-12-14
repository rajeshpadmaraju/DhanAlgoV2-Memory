"""More entry ideas on the same simple simulation, each over a small grid, to see which hold up when settings move."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from explore import *
import statistics as st
U = 40.0
for k, d in enumerate(D):
    day = DAYSD[d]; acc = 0; day.mean = []
    for j, s in enumerate(day.spot): acc += s; day.mean.append(acc / (j + 1))
    day.prev = DAYSD[D[k - 1]] if k else None
def back(day, i, minutes):
    j = i
    while j > 0 and day.m[i] - day.m[j] < minutes: j -= 1
    return j if day.m[i] - day.m[j] >= minutes - 1 else None
def flow(day, i, win, band=200):
    j = back(day, i, win)
    if j is None: return None
    a, c = day.snaps[j], day.snaps[i]; ce0 = pe0 = dce = dpe = 0
    for K, p in c.points.items():
        q = a.points.get(K)
        if q is None or abs(K - c.spot) > band: continue
        ce0 += q.ce_oi; pe0 += q.pe_oi; dce += p.ce_oi - q.ce_oi; dpe += p.pe_oi - q.pe_oi
    return (dpe - dce) / (ce0 + pe0) if ce0 > 0 and pe0 > 0 else None
def flow_sig(win=15, thr=.03, confirm=0):
    def f(day, i):
        x = flow(day, i, win)
        if x is None or abs(x) < thr: return None
        j = back(day, i, win); mv = day.spot[i] - day.spot[j]
        if x > 0 and mv >= confirm: return "CE", x
        if x < 0 and -mv >= confirm: return "PE", x
    return f
def orb(rng=60, buf=5, once=True):
    done = {}
    def f(day, i):
        end = 555 + rng
        if day.m[i] < end: return None
        xs = [day.spot[j] for j in range(i) if day.m[j] < end]
        if len(xs) < rng: return None
        h, l = max(xs), min(xs); s = day.spot[i]; key = None
        if s > h + buf: key = (day.d, "CE")
        elif s < l - buf: key = (day.d, "PE")
        if key and not (once and key in done): done[key] = 1; return key[1], 0
    return f
def revert(dist=1.5, stall=3):
    def f(day, i):
        j = back(day, i, stall)
        if j is None or day.m[i] < 600: return None
        gap = day.spot[i] - day.mean[i]
        if gap >= dist * U and day.spot[i] <= day.spot[j]: return "PE", gap
        if gap <= -dist * U and day.spot[i] >= day.spot[j]: return "CE", gap
    return f
def two_hour(read=120, trend_units=1.0, pull=10, mode="both"):
    cache = {}
    def f(day, i):
        t0 = 555 + read
        if day.m[i] < t0: return None
        if day.d not in cache:
            idx = [j for j in range(len(day.m)) if day.m[j] < t0]
            if len(idx) < read: cache[day.d] = None
            else:
                xs = [day.spot[j] for j in idx]; last = idx[-1]; mv = xs[-1] - xs[0]; dirn = 0
                if abs(mv) >= trend_units * U and (xs[-1] - day.mean[last]) * mv > 0: dirn = 1 if mv > 0 else -1
                cache[day.d] = (dirn, max(xs), min(xs))
        c = cache[day.d]
        if c is None: return None
        dirn, h, l = c; s = day.spot[i]; j = back(day, i, 2)
        if j is None: return None
        turn_up, turn_dn = s > day.spot[j], s < day.spot[j]
        if dirn and mode in ("both", "trend"):
            near = abs(s - day.mean[i]) <= pull
            if dirn > 0 and near and turn_up: return "CE", "trend"
            if dirn < 0 and near and turn_dn: return "PE", "trend"
        if not dirn and mode in ("both", "range"):
            if s >= h - pull and turn_dn: return "PE", "range"
            if s <= l + pull and turn_up: return "CE", "range"
    return f
def prev_level(buf=5, mode="break"):
    done = {}
    def f(day, i):
        if day.prev is None or len(day.prev.spot) < 400: return None
        h, l = max(day.prev.spot), min(day.prev.spot); s = day.spot[i]; key = None
        if s > h + buf: key = (day.d, "CE")
        elif s < l - buf: key = (day.d, "PE")
        if key and key not in done:
            done[key] = 1; ot = key[1]
            return (ot if mode == "break" else ("PE" if ot == "CE" else "CE")), 0
    return f
EXITS = [(.12, None, None, .08, 20), (.12, .08, .08, None, 30), (.15, .10, .10, None, 30), (.20, .10, .10, None, None), (.10, None, None, .049, 15), (.20, .10, .10, None, 10)]
def grid(name, makers, windows=((630, 840), (660, 840))):
    tot = []; rows = []
    for lab, mk in makers:
        for (st_, en) in windows:
            for ex in EXITS:
                stop, arm, tr, tg, hold = ex
                r = run(mk(), stop, arm, tr, tg, hold, st_, en, 15)
                dn = {d: sum(t[2] for t in v) for d, v in r.items()}; n = sum(len(v) for v in r.values())
                tot.append(sum(dn.values())); rows.append((sum(dn.values()), lab, st_, ex, n, min(dn.values()), sum(v > 0 for v in dn.values()), sum(v < 0 for v in dn.values()), sum(v for d, v in dn.items() if d not in EXPIRY), dn))
    pos = sum(t > 0 for t in tot)
    print(f"\n## {name}: {len(tot)} settings, {pos} positive ({pos/len(tot):.0%}), median {st.median(tot):+,.0f}, best {max(tot):+,.0f}, worst {min(tot):+,.0f}")
    by = {}
    for r in rows: by.setdefault(r[1], []).append(r[0])
    for lab, v in by.items(): print(f"   {lab:38s} positive {sum(x>0 for x in v)}/{len(v)} median {st.median(v):+9,.0f}")
    for r in sorted(rows, key=lambda r: -r[0])[:3]:
        print(f"   top: {r[1]} from {r[2]//60}:{r[2]%60:02d} exit{r[3]} total {r[0]:+,.0f} non-exp {r[8]:+,.0f} n {r[4]} worst {r[5]:+,.0f} up/dn {r[6]}/{r[7]} | " + " ".join(f"{r[9][d]/1000:+.1f}" for d in D))
if __name__ == "__main__":
    grid("OI flow (writers' net flow near the money)", [(f"flow {w}m thr {t} confirm {c}", (lambda w=w, t=t, c=c: flow_sig(w, t, c))) for w in (10, 15, 30) for t in (.02, .03, .05) for c in (0, 10)])
    grid("Opening range break", [(f"ORB {r}m buf {b}", (lambda r=r, b=b: orb(r, b))) for r in (30, 60, 90) for b in (0, 5, 10)], windows=((585, 840), (660, 840)))
    grid("Stretch from session average, then stall (reversion)", [(f"revert {d}u stall {s}m", (lambda d=d, s=s: revert(d, s))) for d in (1.0, 1.5, 2.0) for s in (2, 5)])
    grid("Two-hour read", [(f"2h read {r}m trend {t}u pull {p} {m}", (lambda r=r, t=t, p=p, m=m: two_hour(r, t, p, m))) for r in (105, 120) for t in (1.0, 1.5) for p in (8, 15) for m in ("both", "trend", "range")], windows=((675, 840),))
    grid("Previous day's high/low", [(f"prev {m} buf {b}", (lambda b=b, m=m: prev_level(b, m))) for b in (0, 5, 10) for m in ("break", "reject")], windows=((585, 840), (660, 840)))
    grid("Rapid OI build, with it", [(f"OI +{p:.0%} in {w}m min {l}", (lambda w=w, p=p, l=l: rapid_oi(w, p, l))) for w in (5, 10, 15) for p in (.05, .10, .20) for l in (5000, 20000)])
    grid("15-min candle break", [(f"buf {b} body {bd} trend {t}", (lambda b=b, bd=bd, t=t: candle_break(b, bd, t))) for b in (0, 5, 10) for bd in (0, 25) for t in (False, True)])
