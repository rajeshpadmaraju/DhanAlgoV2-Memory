"""Out-of-sample check of the PDH/PDL wall rule on the 1-minute history (2025 and 2026).

Rule frozen from the recorded days (wall_reverse.py): at the first touch of yesterday's high or low,
top-3 OI wall within 50 points of the level -> trade the BREAK, no wall -> trade the BOUNCE.

NIFTY: Dhan's own 1-minute candles (data/server/nifty/nifty-1m-YEAR.csv.gz); PDH/PDL from them.
Touch: first candle 09:16-14:59 whose high (from below) / low (from above) reaches the level;
side = where the 09:15 candle closed.
Wall: option OI at the minute BEFORE the touch, strikes of the ATM +-10 window
(call OI above spot when coming from below, put OI below spot when coming from above).
Trade: ATM (spot at the touch candle's close), bought at the OPEN of the next minute +0.5%,
sold -0.5% at the open of the minute N later (15/30/60) or 15:15, or on a NIFTY points stop/target
(by candle high/low, stop first when a candle has both). 5 lots x 65 = 325, Dhan charges.
"""
import csv, gzip, os, sys, datetime as dt
from collections import defaultdict
import numpy as np

sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/r_strategies_2026-12-16")
os.environ["R_UNLOCK_2026"] = "1"
from bench import ALL, day, charges  # noqa: E402

N = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/nifty"
QTY, SLIP = 325, 0.005
END = 360  # 15:15 as minute index from 09:15


def nifty():
    out = defaultdict(lambda: np.full((375, 4), np.nan))
    for y in (2025, 2026):
        with gzip.open(f"{N}/nifty-1m-{y}.csv.gz", "rt") as fh:
            for r in csv.DictReader(fh):
                t = dt.datetime.utcfromtimestamp(int(r["ts"]))  # ts is already IST
                m = t.hour * 60 + t.minute - 555
                if 0 <= m < 375:
                    out[t.date().isoformat()][m] = [float(r[c]) for c in ("open", "high", "low", "close")]
    return out


def ffill(a):
    a = a.copy()
    for m in range(1, len(a)):
        if np.isnan(a[m, 0]):
            a[m] = a[m - 1]
    return a


def wall_rank(z, t, side, lvl):
    """rank (1 = biggest) of the best strike within 50 pts of lvl, among that side's strikes, at minute t"""
    col = 0 if side == "below" else 1
    s = z.s[t]
    oi = {}
    for i, k in enumerate(z.K):
        v = z.OI[t, i, col]
        if np.isnan(v) or v <= 0:
            continue
        if (col == 0 and k > s) or (col == 1 and k < s):
            oi[k] = v
    if not oi:
        return None
    ranked = sorted(oi, key=lambda k: -oi[k])
    near = [k for k in oi if abs(k - lvl) <= 50]
    return min(ranked.index(k) for k in near) + 1 if near else 99


def opt(z, k, typ, m, field):
    i = z.ki(k)
    if i is None:
        return np.nan
    A = z.O if field == "open" else z.C
    side = 0 if typ == "CE" else 1
    for q in range(m, max(m - 5, -1), -1):  # walk back over a missing minute or two
        v = (A if q == m else z.C)[q, i, side]
        if not np.isnan(v):
            return v
    return np.nan


def exit_minute(c, e, sign, rule):
    if rule.endswith("m"):
        return min(e + int(rule[:-1]), END)
    if rule == "1515":
        return END
    stop, tgt = map(float, rule[3:].split("/"))
    n0 = c[e, 0]
    for q in range(e, END):
        lo, hi = (c[q, 2] - n0) * sign, (c[q, 1] - n0) * sign
        if sign < 0:
            lo, hi = hi, lo
        if lo <= -stop:
            return q + 1
        if hi >= tgt:
            return q + 1
    return END


RULES = ["15m", "30m", "60m", "1515", "pts15/30", "pts20/40"]


def main():
    C = nifty()
    days = [x for x in ALL if x[:4] in ("2025", "2026") and x in C]
    rows, skipped = [], defaultdict(int)
    for a, b in zip(days, days[1:]):
        p, c = ffill(C[a]), ffill(C[b])
        if np.isnan(p[:, 1]).all() or np.isnan(c[0, 3]):
            skipped["no nifty"] += 1; continue
        pdh, pdl = np.nanmax(p[:, 1]), np.nanmin(p[:, 2])
        try:
            z = day(b)
        except Exception:
            skipped["no options"] += 1; continue
        for name, lvl in (("PDH", pdh), ("PDL", pdl)):
            side = "below" if c[0, 3] < lvl else "above"
            t = next((m for m in range(1, 345) if (side == "below" and c[m, 1] >= lvl) or (side == "above" and c[m, 2] <= lvl)), None)
            if t is None:
                continue
            rank = wall_rank(z, t - 1, side, lvl)
            if rank is None:
                skipped["no OI"] += 1; continue
            sign_thru = 1 if side == "below" else -1
            mv = {k: (c[min(t + k, 374), 3] - lvl) * sign_thru for k in (15, 30, 60)}
            k = round(c[t, 3] / 50) * 50
            for kind in ("bounce", "break"):
                typ = ("PE" if side == "below" else "CE") if kind == "bounce" else ("CE" if side == "below" else "PE")
                e = t + 1
                p_in = opt(z, k, typ, e, "open")
                if np.isnan(p_in) or p_in < 5:
                    skipped["no price"] += 1; continue
                for rule in RULES:
                    x = exit_minute(c, e, 1 if typ == "CE" else -1, rule)
                    p_out = opt(z, k, typ, min(x, 374), "open")
                    if np.isnan(p_out):
                        continue
                    buy, sell = p_in * (1 + SLIP), max(0.05, p_out * (1 - SLIP))
                    net = (sell - buy) * QTY - charges(buy * QTY, sell * QTY, 2)
                    rows.append(dict(day=b, level=name, side=side, lvl=lvl, t=t, rank=rank, kind=kind, rule=rule,
                                     typ=typ, strike=k, p_in=p_in, p_out=p_out, net=net, **{f"m{q}": v for q, v in mv.items()}))
    import pickle
    pickle.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "history_rows.pkl"), "wb"))
    print("skipped", dict(skipped))

    def period(x):
        if x < "2026-01-01": return "2025"
        if x < "2026-12-01": return "2026 Jan-Nov"
        return "2026 Dec 1-15"
    print("\nNIFTY after the touch (one row per touch; + = through the level)")
    T = {(r["day"], r["level"]): r for r in rows if r["kind"] == "bounce" and r["rule"] == "60m"}
    for per in ("2025", "2026 Jan-Nov", "2026 Dec 1-15"):
        for wname, f in (("top-3 wall", lambda r: r["rank"] <= 3), ("no wall", lambda r: r["rank"] > 3)):
            xs = [r for r in T.values() if period(r["day"]) == per and f(r)]
            if xs:
                print(f"  {per:14} {wname:11} n {len(xs):3}  " + "  ".join(
                    f"{q}m thru {np.mean([r[f'm{q}'] > 0 for r in xs]):4.0%} avg {np.mean([r[f'm{q}'] for r in xs]):+6.1f}" for q in (15, 30, 60)))

    print("\nOPTION TRADES, 5 lots, after charges")
    print(f"  {'version':34} {'exit':8} {'period':14} {'n':>4} {'won':>5} {'net':>10} {'per trade':>9} {'w/o best 2':>10}")
    versions = {
        "WALL RULE (wall->break, else bounce)": lambda r: r["kind"] == ("break" if r["rank"] <= 3 else "bounce"),
        "usual (wall->bounce, else break)": lambda r: r["kind"] == ("bounce" if r["rank"] <= 3 else "break"),
        "bounce always": lambda r: r["kind"] == "bounce",
        "break always": lambda r: r["kind"] == "break",
    }
    for vname, f in versions.items():
        for rule in RULES:
            for per in ("2025", "2026 Jan-Nov", "2026 Dec 1-15"):
                xs = sorted(r["net"] for r in rows if r["rule"] == rule and period(r["day"]) == per and f(r))
                if xs:
                    print(f"  {vname:34} {rule:8} {per:14} {len(xs):4} {np.mean(np.array(xs) > 0):5.0%} {sum(xs):10.0f} {np.mean(xs):9.0f} {sum(xs[:-2]):10.0f}")
        print()


if __name__ == "__main__":
    main()
