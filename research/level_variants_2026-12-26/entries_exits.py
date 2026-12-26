"""Entry and exit combinations on the level touch (26 Dec 2026). The user: "why hold 60 minutes ..
different rules or signals for exit, and for entry also different combinations".

4 levels x 5 direction rules x 8 entries x 17 exits.
(27 Dec: the first run read every '15 min' entry with a 5-minute window; fixed, and 'close 10 pts past, 5 min' added.) 10 lots, 0.5% slippage each side, Dhan charges,
day stop Rs 1,000 per lot, no entry from 13:00 on expiry day, one trade per level per day, all out 15:15.
Signals on a minute's close, filled at the next minute's open. Chosen on 2025, checked on 2026 (to 24 Dec).
"""
import os, sys, pickle, itertools
from collections import defaultdict
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from levels import stats  # noqa: E402
from a4_versions import price, QTY, SLIP, DAY_STOP, EXPIRY_BLOCK, LAST_ENTRY  # noqa: E402
from bench import charges  # noqa: E402
from history import END  # noqa: E402

LEVELS = {"yesterday high/low": ("days.pkl", "yesterday, full day (A4 V6 as built)"),
          "yesterday high/low from 11:26": ("days.pkl", "yesterday from 11:26 (the 23 Dec accident)"),
          "turning points, 3 days": ("days2.pkl", "MOVE turning points, 3 days"),
          "biggest OI strike each side": ("days2.pkl", "LIQ biggest OI strike each side")}
RULES = {"V6 (wall bounce, no wall break)": "usual", "A4 (wall break, no wall bounce)": "reverse",
         "always bounce": "bounce", "always break": "break", "whichever confirms first": "first"}
ENTRIES = ["at the touch", "1-min close, 5 min", "1-min close, 15 min", "close 10 pts past, 5 min", "close 10 pts past, 15 min", "two closes in a row",
           "5-min candle close", "retest after confirm"]
EXITS = ["hold 15", "hold 30", "hold 60", "hold 120", "to 15:15", "NIFTY stop 20 / target 40",
         "premium -15% / +30%", "premium -20% / +40%", "premium -30% / +60%", "premium -25% / +25%",
         "trail 20% from peak", "trail 30% from peak", "level fails", "level fails or 60 min", "level fails or +50%",
         "NIFTY crosses 20 EMA", "10-min structure break"]
D = None


def load():
    a = {d["day"]: d for d in pickle.load(open(os.path.join(HERE, "days.pkl"), "rb"))}
    b = {d["day"]: d for d in pickle.load(open(os.path.join(HERE, "days2.pkl"), "rb"))}
    src = {"days.pkl": a, "days2.pkl": b}
    out = []
    for x in sorted(set(a) & set(b)):
        d = dict(a[x]); d.pop("lvs")
        d["L"] = {n: src[f][x]["lvs"][k] for n, (f, k) in LEVELS.items()}
        c = d["c"][:, 3].astype(float); e = np.empty(375); e[0] = c[0]
        for m in range(1, 375):
            e[m] = e[m - 1] + (c[m] - e[m - 1]) * 2 / 21
        d["ema"] = e
        out.append(d)
    return out


def entry(c, L, want, how):
    """(minute of the signal, BREAK/BOUNCE) or None. thru > 0 = NIFTY closed past the level."""
    t, lvl, sgn = L["t"], L["lvl"], (1 if L["side"] == "below" else -1)
    thru = lambda m: (c[m, 3] - lvl) * sgn
    ok = lambda k: want in (k, None)
    if how == "at the touch":
        return (t, want) if want else None
    if how in ("1-min close, 5 min", "1-min close, 15 min", "close 10 pts past, 5 min", "close 10 pts past, 15 min", "retest after confirm"):
        w = 5 if how.endswith(", 5 min") else 15; buf = 10 if "10 pts" in how else 0
        hit = None
        for m in range(t, min(t + w, 374)):
            if ok("BREAK") and thru(m) >= buf:
                hit = (m, "BREAK"); break
            if ok("BOUNCE") and thru(m) <= -buf and (buf or thru(m) < 0):
                hit = (m, "BOUNCE"); break
        if hit is None or how != "retest after confirm":
            return hit
        q0, kind = hit
        for m in range(q0 + 1, min(q0 + 31, 374)):      # NIFTY comes back to the level and closes on the same side again
            back = (c[m, 2] - lvl) * sgn <= 3 if sgn > 0 else (c[m, 1] - lvl) * sgn <= 3
            if kind == "BOUNCE":
                back = (c[m, 1] - lvl) * sgn >= -3 if sgn > 0 else (c[m, 2] - lvl) * sgn >= -3
            if back and ((thru(m) > 0) == (kind == "BREAK")):
                return m, kind
        return None
    if how == "two closes in a row":
        for m in range(t + 1, min(t + 15, 374)):
            a, b = thru(m - 1), thru(m)
            if ok("BREAK") and a >= 0 and b >= 0:
                return m, "BREAK"
            if ok("BOUNCE") and a < 0 and b < 0:
                return m, "BOUNCE"
        return None
    if how == "5-min candle close":
        for m in range(t, min(t + 30, 374)):
            if m % 5 == 4:
                k = "BREAK" if thru(m) >= 0 else "BOUNCE"
                return (m, k) if ok(k) else None
        return None


def exit_minute(d, L, e, typ, k, kind, p_in, how):
    """minute whose OPEN is the sell price"""
    c = d["c"]; s = 1 if typ == "CE" else -1
    if how.startswith("hold"):
        return min(e + int(how.split()[1]), END)
    if how == "to 15:15":
        return END
    cap = min(e + 60, END) if "or 60 min" in how else END
    n0 = c[e, 0]; peak = p_in
    lsg = 1 if L["side"] == "below" else -1
    pct = {"premium -15% / +30%": (.15, .30), "premium -20% / +40%": (.20, .40), "premium -30% / +60%": (.30, .60),
           "premium -25% / +25%": (.25, .25)}.get(how)
    for q in range(e, cap):
        mv = (c[q, 3] - n0) * s
        if how == "NIFTY stop 20 / target 40":
            if mv <= -20 or mv >= 40:
                return q + 1
            continue
        if how.startswith("level fails"):
            thru = (c[q, 3] - L["lvl"]) * lsg
            if (kind == "BREAK" and thru <= -5) or (kind == "BOUNCE" and thru >= 5):
                return q + 1
            if "+50%" not in how:
                continue
        if how == "NIFTY crosses 20 EMA":
            if q >= e + 5 and (c[q, 3] - d["ema"][q]) * s < 0:
                return q + 1
            continue
        if how == "10-min structure break":
            if q >= e + 1:
                a = max(q - 10, 0)
                if (s > 0 and c[q, 3] < c[a:q, 2].min()) or (s < 0 and c[q, 3] > c[a:q, 1].max()):
                    return q + 1
            continue
        p = price(d, k, typ, q, "close")
        if np.isnan(p):
            continue
        if pct and (p <= p_in * (1 - pct[0]) or p >= p_in * (1 + pct[1])):
            return q + 1
        if "+50%" in how and p >= p_in * 1.5:
            return q + 1
        if how.startswith("trail"):
            peak = max(peak, p)
            if p <= peak * (1 - (.2 if "20%" in how else .3)):
                return q + 1
    return cap


def run(P):
    lname, rname, ename, xname = P
    rule = RULES[rname]; trades = []
    for d in D:
        c = d["c"]; cands = []
        for L in d["L"][lname]:
            wall = L["rank"][50] <= 3
            want = {"reverse": "BREAK" if wall else "BOUNCE", "usual": "BOUNCE" if wall else "BREAK",
                    "break": "BREAK", "bounce": "BOUNCE", "first": None}[rule]
            hit = entry(c, L, want, ename)
            if hit is None:
                continue
            q, kind = hit; e = q + 1
            if e > LAST_ENTRY:
                continue
            sgn = 1 if L["side"] == "below" else -1
            typ = "CE" if (sgn > 0) == (kind == "BREAK") else "PE"
            cands.append((e, typ, round(c[q, 3] / 50) * 50, kind, L))
        done = []
        for e, typ, k, kind, L in sorted(cands, key=lambda x: x[0]):
            if (d["exp"] and e >= EXPIRY_BLOCK) or sum(n for x, n in done if x <= e) <= -DAY_STOP:
                continue
            p_in = price(d, k, typ, e, "open")
            if np.isnan(p_in) or p_in < 5:
                continue
            x = exit_minute(d, L, e, typ, k, kind, p_in, xname)
            p_out = price(d, k, typ, min(x, 374), "open")
            if np.isnan(p_out):
                continue
            buy, sell = p_in * (1 + SLIP), max(.05, p_out * (1 - SLIP))
            net = (sell - buy) * QTY - charges(buy * QTY, sell * QTY, 2)
            done.append((x, net)); trades.append((d["day"], net))
    return P, stats(trades, "2025"), stats(trades, "2026")


def _init():
    global D
    D = load()


def main():
    grid = [g for g in itertools.product(LEVELS, RULES, ENTRIES, EXITS) if not (g[1] == "whichever confirms first" and g[2] == "at the touch")]
    with Pool(8, initializer=_init) as pool:
        R = pool.map(run, grid, chunksize=20)
    pickle.dump(R, open(os.path.join(HERE, "entries_exits.pkl"), "wb"))
    report(R)


def report(R):
    print(f"{len(R)} versions, 10 lots, after charges. 2025 = choose, 2026 (to 24 Dec) = check. w/o5 = without the 5 best days\n")
    fmt = lambda P, a, b: (f"  {P[0][:26]:26} | {P[1][:24]:24} | {P[2][:24]:24} | {P[3][:25]:25} | {a['n']:4} {a['net']:9.0f} {a['wo5']:9.0f} {a['t']:5.2f} | "
                           f"{b['n']:4} {b['net']:9.0f} {b['wo5']:9.0f} {b['t']:5.2f}")
    head = f"  {'level':26} | {'rule':24} | {'entry':24} | {'exit':25} | {'n':>4} {'2025 net':>9} {'w/o5':>9} {'t':>5} | {'n':>4} {'2026 net':>9} {'w/o5':>9} {'t':>5}"
    up = [r for r in R if r[1]["net"] > 0 and r[2]["net"] > 0]
    wo = [r for r in up if r[1]["wo5"] > 0 and r[2]["wo5"] > 0]
    t2 = [r for r in R if r[1]["t"] > 2 and r[2]["t"] > 2]
    print(f"up in 2025: {sum(r[1]['net'] > 0 for r in R)}; up in 2026: {sum(r[2]['net'] > 0 for r in R)}; up in both: {len(up)}; "
          f"up in both without the best 5 days: {len(wo)}; t above 2 in both: {len(t2)}")
    a25 = np.array([r[1]["net"] for r in R]); a26 = np.array([r[2]["net"] for r in R])
    print(f"2025 vs 2026 across versions: correlation {np.corrcoef(a25, a26)[0, 1]:.2f}; average version 2025 {a25.mean():.0f}, 2026 {a26.mean():.0f}\n")
    sel = [r for r in R if r[1]["t"] > 2]
    print(f"CHOSEN ON 2025 (t above 2): {len(sel)} versions; in 2026: {sum(r[2]['net'] > 0 for r in sel)} up, average {np.mean([r[2]['net'] for r in sel]) if sel else 0:.0f}, "
          f"average t {np.mean([r[2]['t'] for r in sel]) if sel else 0:.2f}")
    print("\nBEST 20 ON 2025 and their 2026"); print(head)
    for r in sorted(R, key=lambda r: -r[1]["net"])[:20]:
        print(fmt(*r))
    print("\nUP IN BOTH YEARS WITHOUT THE BEST 5 DAYS"); print(head)
    for r in sorted(wo, key=lambda r: -(r[1]["t"] + r[2]["t"]))[:25]:
        print(fmt(*r))
    print("\nBEST 15 BY THE WEAKER YEAR'S t"); print(head)
    for r in sorted(R, key=lambda r: -min(r[1]["t"], r[2]["t"]))[:15]:
        print(fmt(*r))
    for i, nm in enumerate(("LEVEL", "RULE", "ENTRY", "EXIT")):
        print(f"\nAVERAGE OVER ALL VERSIONS BY {nm}")
        g = defaultdict(list)
        for r in R:
            g[r[0][i]].append(r)
        print(f"  {'':32} {'versions':>8} {'2025 avg':>9} {'2026 avg':>9} {'up both':>8} {'avg trades/yr':>13}")
        for k, v in sorted(g.items(), key=lambda kv: -(np.mean([r[1]['net'] for r in kv[1]]) + np.mean([r[2]['net'] for r in kv[1]]))):
            print(f"  {k:32} {len(v):8} {np.mean([r[1]['net'] for r in v]):9.0f} {np.mean([r[2]['net'] for r in v]):9.0f} "
                  f"{sum(r[1]['net'] > 0 and r[2]['net'] > 0 for r in v):8} {np.mean([(r[1]['n'] + r[2]['n']) / 2 for r in v]):13.0f}")


if __name__ == "__main__":
    main()
