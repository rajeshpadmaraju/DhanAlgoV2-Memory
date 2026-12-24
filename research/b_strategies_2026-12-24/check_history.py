"""Every history trade checked again with separate code (numpy on the raw candles and option rows; nothing from b_bands.py):
 1. entry rule true on the candle that had just closed (B1-B5, B8's breakout, B9's re-entry; not B6, B7 and the OI part of B8, B9)
 2. exit rule true at the exit, and not already true at an earlier check for the NIFTY stop / target / candle close (B2, B3, B4)
 3. buy and sell price from the option file, 0.5% slippage, net with charges
 4. no signal of B1-B4 was missed: each one is a trade, or there is a rule that blocks it."""
import csv, gzip, os, pickle, sys
from collections import Counter, defaultdict
import datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "strategy_finder"))
from data import bench
B = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/nifty"
from app.modules.strategies.charges import compute_charges
X = pickle.load(open(f"{HERE}/history_trades.pkl", "rb")); T = X["trades"]; DAYS = X["days"]
rows = []
for y in (2024, 2025, 2026):
    with gzip.open(f"{B}/nifty-1m-{y}.csv.gz", "rt") as fh:
        rows += [(int(r["ts"]), float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])) for r in csv.DictReader(fh) if int(r["ts"]) >= 1733011200]
a = np.array(rows); ts = a[:, 0].astype(int); one = {int(r[0]): r[1:] for r in a}
key = ts // 300; uk, first = np.unique(key, return_index=True); last = np.r_[first[1:], len(key)] - 1
ST = uk * 300; O, C = a[first, 1], a[last, 4]; H, L = np.maximum.reduceat(a[:, 2], first), np.minimum.reduceat(a[:, 3], first)
w = np.lib.stride_tricks.sliding_window_view(C, 20); MID = np.r_[np.full(19, np.nan), w.mean(1)]; SD = np.r_[np.full(19, np.nan), w.std(1)]
UP, LO, W = MID + 2 * SD, MID - 2 * SD, 4 * SD / MID
d = np.diff(C, prepend=C[0]); g, l = np.maximum(d, 0), np.maximum(-d, 0); RSI = np.full(len(C), 50.0); ag, al = g[1:15].mean(), l[1:15].mean()
for i in range(15, len(C)): ag, al = (ag * 13 + g[i]) / 14, (al * 13 + l[i]) / 14; RSI[i] = 100 - 100 / (1 + ag / al)
low125 = np.full(len(W), False)
for i in range(150, len(W)): low125[i] = W[i] <= W[i - 124:i].min()
day0 = lambda x: int(dt.datetime.fromisoformat(x + "T00:00:00+00:00").timestamp())   # noqa: E731
sec = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:])   # noqa: E731


def rule(s, i):
    """+1 / -1 / 0: what the strategy should do on candle i."""
    for sg in (1, -1):
        out = (lambda k: C[k] > UP[k]) if sg > 0 else (lambda k: C[k] < LO[k]); opp = (lambda k: C[k] < LO[k]) if sg > 0 else (lambda k: C[k] > UP[k])
        if s == "B1" and out(i) and not out(i - 1) and low125[i - 6:i].any(): return sg
        if s == "B2" and out(i) and out(i - 1) and not out(i - 2) and (MID[i] - MID[i - 3]) * sg > 0: return sg
        if s in ("B3", "B9") and opp(i - 1) and LO[i] <= C[i] <= UP[i]: return sg
        if s == "B4" and abs(C[i - 1] - MID[i - 1]) <= SD[i - 1] and SD[i] < (C[i] - MID[i]) * sg <= 2 * SD[i]: return sg
        if s == "B8" and out(i) and not out(i - 1): return sg
        if s == "B5":
            for k in range(i - 1, i - 4, -1):
                if (L[k] <= LO[k] and RSI[k] <= 30.3) if sg > 0 else (H[k] >= UP[k] and RSI[k] >= 69.7):
                    if (C[i] > H[k]) if sg > 0 else (C[i] < L[k]): return sg
    return 0


bad, n = Counter(), Counter(); show = defaultdict(list); Z = {}
def fail(what, t): bad[what] += 1; show[what].append(f"{t['s'][:2]} {t['day']} {t['entry']}-{t['exit']} {t['typ']} {t['reason']}")
for t in T:
    s, z0, sg = t["s"][:2], day0(t["day"]), 1 if t["typ"] == "CE" else -1
    if t["day"] not in Z:
        Z.clear(); Z[t["day"]] = bench.Day(t["day"])
    z = Z[t["day"]]; e, x = z0 + sec(t["entry"]), z0 + sec(t["exit"]); i = int(np.searchsorted(ST, e - 300, side="right")) - 1
    n["trades"] += 1
    if e - (ST[i] + 300) != 1: fail("timing", t)
    if s not in ("B6", "B7") and t["day"] not in ("2025-10-23", "2026-11-09"):
        n["entry rule"] += 1
        if rule(s, i) != sg: fail("entry rule", t)
    em, xm, xs = (e % 86400) // 60 - 555, (x % 86400) // 60 - 555, x % 60
    spot = one[x - 1][0] if xs == 1 else one.get(x - 59, [0, 0, 0, 0])[3] if xs == 59 else None
    if t["strike"] != round(one[e - 1][0] / 50) * 50: fail("strike", t)
    j = z.ki(t["strike"]); sd = 0 if sg > 0 else 1; c = int(np.searchsorted(ST, x - 300, side="right")) - 1
    lvl = MID[c] if s in ("B3", "B5", "B9") else (UP[c] if sg > 0 else LO[c]); r = t["reason"]
    ok = {"sl_spot": lambda: (spot - t["stop"]) * sg < 0, "band_target": lambda: (spot - lvl) * sg >= 0, "time_exit": lambda: t["exit"] >= "15:10:00",
          "band_close_exit": lambda: x - ST[c] - 300 == 1 and ST[c] + 300 > e and ((C[c] - MID[c]) * sg < (SD[c] if s == "B4" else 0)), "sl_premium": lambda: True}[r]()
    if not ok: fail("exit rule", t)
    if s in ("B2", "B4") :                                                       # was an earlier candle already the exit?
        k = i + 1
        while ST[k] + 300 < x - 1:
            if (C[k] - MID[k]) * sg < (SD[k] if s == "B4" else 0) and ST[k] + 300 < z0 + 54600: fail("late exit", t); break
            k += 1
    if s == "B3" and r != "sl_premium":
        for m in range(e - 1, x - 1, 60):
            p = one.get(m)
            if p is None: continue
            q = int(np.searchsorted(ST, m + 59 - 300, side="right")) - 1
            if m + 59 < x and ((p[3] - t["stop"]) * sg < 0 or (p[3] - MID[q]) * sg >= 0): fail("late exit", t); break
    pi = z.O[em, j, sd]
    if not np.isnan(pi):
        n["buy price"] += 1
        if abs(pi * 1.005 - t["p_in"]) > .011: fail("buy price", t)
    po = z.O[xm, j, sd] if xs == 1 else z.C[xm, j, sd] if xs == 59 else min(round(t["p_in"] * .7, 2), z.O[xm, j, sd])
    if xs == 30 and not z.L[xm, j, sd] <= round(t["p_in"] * .7, 2): fail("stop not reached", t)
    if not np.isnan(po):
        n["sell price"] += 1
        if abs(po * .995 - t["p_out"]) > .011: fail("sell price", t)
    if abs((t["p_out"] - t["p_in"]) * 650 - compute_charges(t["p_in"] * 650, t["p_out"] * 650, 2)["total"] - t["net"]) > 1: fail("net", t)

# 4. missed signals
by = defaultdict(list)
for t in T: by[(t["s"][:2], t["day"])].append(t)
why = Counter()
for x in DAYS:
    if x in ("2025-10-23", "2026-11-09"): continue
    z = bench.Day(x); z0 = day0(x)
    for i in np.nonzero((ST >= z0 + 33300) & (ST < z0 + 55800))[0]:
        e = int(ST[i]) + 301; m = (e % 86400) // 60
        for s in ("B1", "B2", "B3", "B4"):
            sg = rule(s, i)
            if not sg: continue
            n["signals B1-B4"] += 1
            mine = by[(s, x)]; hit = [t for t in mine if z0 + sec(t["entry"]) == e]
            if hit: why["traded"] += 1; continue
            if not 570 <= m <= 885: why["outside 09:30-14:45"] += 1; continue
            sp = one[e - 1][0]; j = z.ki(round(sp / 50) * 50); stop = min(L[i - 1], L[i]) if sg > 0 else max(H[i - 1], H[i]); pr = z.O[m - 555, j, 0 if sg > 0 else 1] if j is not None else np.nan
            if z.exp == x and m >= 780: why["expiry afternoon"] += 1
            elif any(z0 + sec(t["entry"]) < e <= z0 + sec(t["exit"]) for t in mine): why["already in a trade"] += 1
            elif any(0 <= e - (z0 + sec(t["exit"])) < 900 for t in mine): why["15-minute pause"] += 1
            elif sum(t["net"] for t in mine if z0 + sec(t["exit"]) < e) <= -10000: why["day stop"] += 1
            elif s == "B3" and (sp - stop) * sg <= 0: why["NIFTY already past the stop"] += 1
            elif s == "B3" and (MID[i] - sp) * sg < 10: why["under 10 points to the target"] += 1
            elif not pr >= 20: why["option under Rs 20 (or no price)"] += 1
            else: bad["MISSED"] += 1; show["MISSED"].append(f"{s} {x} {m // 60}:{m % 60:02d} {sg}")
print("checked:", dict(n)); print("do not agree:", dict(bad) or "none"); print("what became of every B1-B4 signal:", dict(why))
for k, v in show.items(): print(k, v[:6])
