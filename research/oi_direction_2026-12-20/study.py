"""
Level 2 (user, 20 Dec 2026): does OI build-up between 09:15 and 10:30 tell the direction of NIFTY?
Data: 1-minute option history (ATM-10..ATM+10, CE and PE, OI at the end of each minute, NIFTY spot), 2026 and 2025.
At each decision minute t from 09:30 to 10:30 (every minute), near the money = the 11 strikes ATM-5..ATM+5:

 Signal 1, "writing balance": (PE OI added - CE OI added) / near-money OI at the start, over a lookback L
          (15 minutes, and since 09:15). More PE written = support below = UP; more CE written = DOWN.
 Signal 2, "build-up type" of the ATM CE and the ATM PE over the last 15 minutes (price and OI together):
          long build-up (price up, OI up), short build-up (price down, OI up), short covering (price up, OI down),
          long unwinding (price down, OI down). Bullish read: CE long build-up / short covering, PE short build-up / long
          unwinding; bearish the mirror. Both legs agreeing = signal.
 Outcome: NIFTY's move over the next 15 and 30 minutes, in the signal's direction; and the trade: buy the ATM option of
          the signal's side at its close + 0.5%, sell 15 / 30 minutes later at its close - 0.5%.
Strength: the 2026 values are cut into fifths (quintiles); the same cut points are used on 2025 (no peeking).
Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import csv, gzip, json, statistics as st, collections, datetime as dt
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
HIST = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/nifty_1m"
OPEN, NEAR, COST = 9 * 60 + 15, 5, 0.005
T0, T1 = 15, 75                                    # decision minutes 09:30 .. 10:30
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

def read(path):
    spot, oi, px = {}, collections.defaultdict(dict), collections.defaultdict(dict)
    with gzip.open(path, "rt") as fh:
        for r in csv.DictReader(fh):
            t = dt.datetime.fromtimestamp(int(r["ts"]), IST); m = t.hour * 60 + t.minute - OPEN
            if not 0 <= m < 375: continue
            k = (r["type"], float(r["strike"])); spot[m] = float(r["spot"])
            oi[k][m] = float(r["oi"]); px[k][m] = float(r["close"])
    return spot, oi, px

def near_change(oi, atm, a, b):
    """(PE added, CE added, near OI at a) over ATM-5..ATM+5 between minutes a and b."""
    pe = ce = base = 0.0; n = 0
    for i in range(-NEAR, NEAR + 1):
        k = atm + 50 * i
        for typ in ("PE", "CE"):
            s = oi.get((typ, k), {})
            if a in s and b in s:
                d = s[b] - s[a]; base += s[a]; n += 1
                if typ == "PE": pe += d
                else: ce += d
    return pe, ce, base, n

def buildup(px, oi, k, a, b):
    p, o = px.get(k, {}), oi.get(k, {})
    if not all(m in p and m in o for m in (a, b)): return None
    dp, do = p[b] - p[a], o[b] - o[a]
    if dp == 0 or do == 0: return None
    return ("long" if dp > 0 else "short") if do > 0 else ("covering" if dp > 0 else "unwinding")

def one_day(day):
    spot, oi, px = read(f"{HIST}/{day}.csv.gz")
    if len(spot) < 300 or 0 not in spot: return day, []
    out = []
    for t in range(T0, T1 + 1):
        if t not in spot or t + 30 not in spot: continue
        atm = round(spot[t] / 50) * 50
        row = dict(t=t, n15=(spot[t + 15] - spot[t]) / spot[t], n30=(spot[t + 30] - spot[t]) / spot[t], pts15=spot[t + 15] - spot[t], pts30=spot[t + 30] - spot[t])
        for name, a in (("w15", t - 15), ("wopen", 0)):
            pe, ce, base, n = near_change(oi, atm, a, t)
            if n >= 16 and base > 0: row[name] = (pe - ce) / base
        ce, pe = buildup(px, oi, ("CE", float(atm)), t - 15, t), buildup(px, oi, ("PE", float(atm)), t - 15, t)
        bull = {"CE": ("long", "covering"), "PE": ("short", "unwinding")}
        if ce and pe:
            row["bu"] = 1 if (ce in bull["CE"] and pe in bull["PE"]) else -1 if (ce not in bull["CE"] and pe not in bull["PE"]) else 0
            row["bu_kind"] = f"CE {ce} / PE {pe}"
        for side in ("CE", "PE"):
            s = px.get((side, float(atm)), {})
            for h in (15, 30):
                if t in s and t + h in s and s[t] > 5:
                    row[f"{side}{h}"] = s[t + h] * (1 - COST) / (s[t] * (1 + COST)) - 1
        out.append(row)
    return day, out

def trade(r, up, h):
    v = r.get(f"{'CE' if up else 'PE'}{h}"); return v

def summary(rows, key, cuts, label):
    lines = [f"\n-- {label} --",
             f"{'fifth (by 2026 cut points)':30s} {'cases':>6s} {'days':>5s} | {'NIFTY 15m right':>15s} {'pts':>6s} | {'NIFTY 30m right':>15s} {'pts':>6s} | {'option 15m':>10s} {'won':>4s} | {'option 30m':>10s} {'won':>4s}"]
    groups = collections.defaultdict(list)
    for r in rows:
        if key in r:
            q = sum(r[key] > c for c in cuts); groups[q].append(r)
    names = ["strong DOWN (bottom fifth)", "down", "neutral", "up", "strong UP (top fifth)"]
    for q in range(5):
        G = groups.get(q, [])
        if not G: continue
        up = q >= 3 if q != 2 else None
        if up is None:
            lines.append(f"{names[q]:30s} {len(G):6d} {len({r['day'] for r in G}):5d} | {'(no side)':>15s}"); continue
        sgn = 1 if up else -1
        o15 = [trade(r, up, 15) for r in G if trade(r, up, 15) is not None]; o30 = [trade(r, up, 30) for r in G if trade(r, up, 30) is not None]
        lines.append(f"{names[q]:30s} {len(G):6d} {len({r['day'] for r in G}):5d} | {sum(sgn * r['n15'] > 0 for r in G) / len(G) * 100:14.0f}% {st.mean(sgn * r['pts15'] for r in G):+6.1f} | "
                     f"{sum(sgn * r['n30'] > 0 for r in G) / len(G) * 100:14.0f}% {st.mean(sgn * r['pts30'] for r in G):+6.1f} | "
                     f"{st.mean(o15) * 100:+9.2f}% {sum(x > 0 for x in o15) / len(o15) * 100:3.0f}% | {st.mean(o30) * 100:+9.2f}% {sum(x > 0 for x in o30) / len(o30) * 100:3.0f}%")
    return lines

if __name__ == "__main__":
    files = sorted(p.name[:10] for p in Path(HIST).glob("202[56]-*.csv.gz"))
    with ProcessPoolExecutor(8) as ex:
        res = dict(ex.map(one_day, files, chunksize=4))
    rows = {y: [dict(r, day=d) for d, v in res.items() if d.startswith(y) for r in v] for y in ("2026", "2025")}
    lines = [__doc__.strip()]
    for key, label in (("w15", "Signal 1: writing balance over the last 15 minutes"), ("wopen", "Signal 1: writing balance since 09:15")):
        vals = sorted(r[key] for r in rows["2026"] if key in r)
        cuts = [vals[int(len(vals) * f)] for f in (0.2, 0.4, 0.6, 0.8)]
        for y in ("2026", "2025"):
            lines += summary(rows[y], key, cuts, f"{label}, {y}")
    for y in ("2026", "2025"):
        lines += summary(rows[y], "bu", [-0.5, -0.5, 0.5, 0.5], f"Signal 2: ATM CE and PE build-up agree (DOWN / mixed / UP), {y}")
        kinds = collections.Counter(r["bu_kind"] for r in rows[y] if "bu_kind" in r)
        lines.append("   most common: " + ", ".join(f"{k} {v}" for k, v in kinds.most_common(6)))
    text = "\n".join(lines); print(text); (H / "results.txt").write_text(text)
