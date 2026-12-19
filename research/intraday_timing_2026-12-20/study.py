"""
Level 1 (user, 20 Dec 2026): when during the day does NIFTY move fast and cleanly enough to catch with options?
Data: data/history/nifty_1m (Dhan rolling option history, 1-minute, ATM-10..ATM+10 CE/PE, with NIFTY spot at the end of
each minute). 2025 and 2026 separately (2026 to build on, 2025 to check). Per 15-minute window of the day (09:15 ... 15:15):

 A. NIFTY itself
    move      average |close - close| over the 15 minutes, points and % of NIFTY
    range     average high - low of the minute closes inside the window
    clean     efficiency = |net move| / sum of |1-minute moves| (1 = straight line, 0 = back and forth)
    big       share of windows whose net move is >= 0.15% of NIFTY (about 35-40 points)
 B. Momentum or reversal, for each minute t inside the window:
    last 5 minutes moved >= 0.10% (strong push): does the NEXT 10 minutes keep going (momentum) or turn back?
 C. The option trade that would catch it: at t, after a strong 5-minute push, buy the ATM option on the side of the push
    (CE up, PE down) at its 1-minute close + 0.5%, sell 10 minutes later at its close - 0.5% (spread and slippage):
    average % result, share of winners, and the same for the opposite side (fade).
Expiry days (Thursday to Aug 2025, Tuesday after) are shown apart: options behave differently there.
Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import csv, gzip, sys, json, statistics as st, collections, datetime as dt
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "history"))
HIST = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/nifty_1m"
PUSH, HOLD, BACK, COST = 0.0010, 10, 5, 0.005
OPEN = 9 * 60 + 15

def expiries():
    import hist
    return hist.EXP

def read(path):
    """minute (0 = 09:15) -> spot; (type, strike) -> {minute: close}"""
    spot, opt = {}, collections.defaultdict(dict)
    with gzip.open(path, "rt") as fh:
        for r in csv.DictReader(fh):
            t = dt.datetime.fromtimestamp(int(r["ts"]), dt.timezone(dt.timedelta(hours=5, minutes=30)))
            m = t.hour * 60 + t.minute - OPEN
            if not 0 <= m < 375: continue
            spot[m] = float(r["spot"]); opt[(r["type"], float(r["strike"]))][m] = float(r["close"])
    return spot, opt

def one_day(day):
    spot, opt = read(f"{HIST}/{day}.csv.gz")
    if len(spot) < 300: return day, None
    rows = []                                                     # per window
    for w in range(0, 375, 15):
        mins = [m for m in range(w, w + 16) if m in spot]
        if len(mins) < 12: continue
        a, b = spot[mins[0]], spot[mins[-1]]
        steps = sum(abs(spot[y] - spot[x]) for x, y in zip(mins, mins[1:]))
        closes = [spot[m] for m in mins]
        rows.append(dict(w=w, move=abs(b - a), pct=abs(b - a) / a, range=max(closes) - min(closes), clean=abs(b - a) / steps if steps else 0))
    trades = []                                                   # per strong push
    for t in range(BACK, 375 - HOLD):
        if t not in spot or t - BACK not in spot or t + HOLD not in spot: continue
        push = (spot[t] - spot[t - BACK]) / spot[t - BACK]
        if abs(push) < PUSH: continue
        up = push > 0
        after = (spot[t + HOLD] - spot[t]) / spot[t] * (1 if up else -1)
        k = round(spot[t] / 50) * 50
        res = {}
        for side, typ in (("with", "CE" if up else "PE"), ("fade", "PE" if up else "CE")):
            s = opt.get((typ, float(k)), {})
            if t in s and t + HOLD in s and s[t] > 5:
                res[side] = (s[t + HOLD] * (1 - COST)) / (s[t] * (1 + COST)) - 1
        trades.append(dict(t=t, push=push, after=after, **res))
    return day, dict(windows=rows, trades=trades)

def label(w): return f"{(OPEN + w) // 60:02d}:{(OPEN + w) % 60:02d}"

def report(year, days, exp):
    out = []
    p = lambda *a: out.append(" ".join(str(x) for x in a))
    for kind, keep in (("all days", lambda d: True), ("expiry days", lambda d: exp.get(d) == d), ("other days", lambda d: exp.get(d) != d)):
        D = {d: v for d, v in days.items() if keep(d)}
        if not D: continue
        p(f"\n===== {year}, {kind}: {len(D)} days =====")
        p(f"{'window':>11} | {'NIFTY move':>10} {'%':>6} {'range':>6} {'clean':>5} {'big':>5} | {'pushes':>6} {'keep on':>7} {'after':>6} | {'with %':>7} {'won':>5} | {'fade %':>7} {'won':>5}")
        for w in range(0, 375, 15):
            W = [r for v in D.values() for r in v["windows"] if r["w"] == w]
            T = [x for v in D.values() for x in v["trades"] if w <= x["t"] < w + 15]
            if not W: continue
            wi = [x["with"] for x in T if "with" in x]; fa = [x["fade"] for x in T if "fade" in x]
            p(f"{label(w)}-{label(w + 15)} | {st.mean(r['move'] for r in W):10.1f} {st.mean(r['pct'] for r in W) * 100:5.2f}% {st.mean(r['range'] for r in W):6.1f} {st.mean(r['clean'] for r in W):5.2f} {sum(r['pct'] >= .0015 for r in W) / len(W) * 100:4.0f}% | "
              f"{len(T):6d} {sum(x['after'] > 0 for x in T) / max(len(T), 1) * 100:6.0f}% {st.mean(x['after'] for x in T) * 100 if T else 0:+5.2f}% | "
              f"{st.mean(wi) * 100 if wi else 0:+6.2f}% {sum(x > 0 for x in wi) / max(len(wi), 1) * 100:4.0f}% | {st.mean(fa) * 100 if fa else 0:+6.2f}% {sum(x > 0 for x in fa) / max(len(fa), 1) * 100:4.0f}%")
    return out

if __name__ == "__main__":
    exp = expiries()
    files = sorted(p.name[:10] for p in Path(HIST).glob("202[56]-*.csv.gz"))
    with ProcessPoolExecutor(8) as ex:
        res = dict(r for r in ex.map(one_day, files, chunksize=4) if r[1] is not None)
    lines = [__doc__.strip(), ""]
    for year in ("2026", "2025"):
        lines += report(year, {d: v for d, v in res.items() if d.startswith(year)}, exp)
    text = "\n".join(lines); print(text); (H / "results.txt").write_text(text)
    json.dump({d: v for d, v in res.items()}, open(H / "per_day.json", "w"))
