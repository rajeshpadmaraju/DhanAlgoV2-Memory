"""
S7 Expiry Momentum Scalp on every expiry day of 2026, month by month (user, 23 Dec 2026).
The real strategy code and engine (research/history/hist.py), today's settings: 10 lots, 09:45-12:30, day stop Rs 2,000 per lot.
NIFTY: Dhan's own 1-minute index candles (exact; data/server/nifty), NOT the option history's spot column: the close of
each minute is what the engine sees at the minute's end and 30 s later. Days without exact candles are left out and named.
Options: Dhan's 1-minute option history (real trades). Bid/ask are not in it: 0.12% either side, plus the paper model's 0.5%.
Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import sys, os, gzip, json, collections, dataclasses, statistics as st, datetime as d
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "history"))
import hist
from concurrent.futures import ProcessPoolExecutor
S7 = "S7_EXPIRY_SCALP"
NIFTY = collections.defaultdict(dict); SRC = {}
with gzip.open(hist.B + "/data/server/nifty/nifty-1m-2026.csv.gz", "rt") as fh:
    next(fh)
    for line in fh:
        p = line.rstrip().split(","); day = d.datetime.fromtimestamp(int(p[0]), d.timezone.utc).strftime("%Y-%m-%d")
        NIFTY[day][int(p[0]) - 19800] = float(p[4]); SRC[day] = p[5]
_load = hist.load
def load(day):
    snaps, bars = _load(day); close = NIFTY[day]; out = []; last = None
    for s in snaps:
        t = int(d.datetime.fromisoformat(s.ts).timestamp()); minute = (t // 60 - 1) * 60      # the minute that has just ended
        last = close.get(minute, last)
        if last is None: continue
        new = dict(spot=last, atm=min(s.points, key=lambda k: abs(k - last)))
        out.append(dataclasses.replace(s, **new) if dataclasses.is_dataclass(s) else s.model_copy(update=new))
    return out, bars
hist.load = load
def one(day):
    return day, [dict(day=day, e=t.entry_time[11:19], x=t.exit_time[11:19], k=t.strike, ot=t.option_type.value, ep=t.entry_price, xp=t.exit_price,
                      why=t.exit_reason, net=t.net_pnl, gross=t.gross_pnl, spot=t.entry_spot) for t in hist.run(day, [S7]) if t.strategy == S7]
if __name__ == "__main__":
    exp = [x for x in hist.DAYS if x[:4] == "2026" and hist.EXP.get(x) == x]
    good = [x for x in exp if SRC.get(x) in ("dhan", "ticks") and len(NIFTY[x]) >= 370]
    hist.context_days()
    with ProcessPoolExecutor(8) as ex: R = dict(ex.map(one, good))
    print(f"expiry days in the option history: {len(exp)}, with exact NIFTY candles: {len(good)}, left out: {sorted(set(exp) - set(good))}")
    print("\nMonth    days up  trades won       net |  best day          worst day        | best trade  worst trade")
    allT = [t for v in R.values() for t in v]
    for m in sorted({x[:7] for x in good}):
        D = [x for x in good if x[:7] == m]; T = [t for x in D for t in R[x]]; day = {x: sum(t["net"] for t in R[x]) for x in D}
        b, w = max(day, key=day.get), min(day, key=day.get)
        print(f"{m}  {len(D):3d} {sum(v > 0 for v in day.values()):3d}  {len(T):5d} {sum(t['net'] > 0 for t in T):3d} {sum(day.values()):+10,.0f} | {b[8:]} {day[b]:+9,.0f}  {w[8:]} {day[w]:+9,.0f} | "
              f"{max((t['net'] for t in T), default=0):+9,.0f} {min((t['net'] for t in T), default=0):+9,.0f}")
    day = {x: sum(t["net"] for t in R[x]) for x in good}; net = sum(day.values()); w = [t["net"] for t in allT if t["net"] > 0]; l = [t["net"] for t in allT if t["net"] <= 0]
    print(f"2026     {len(good):3d} {sum(v > 0 for v in day.values()):3d}  {len(allT):5d} {len(w):3d} {net:+10,.0f}  gross {sum(t['gross'] for t in allT):+,.0f}  average win {st.mean(w):+,.0f}, average loss {st.mean(l):+,.0f}")
    top = sorted(day.items(), key=lambda kv: -kv[1]); print("best five days:", [(k, round(v)) for k, v in top[:5]], "| without the best 1 / 3 / 5 days:", *[f"{net - sum(v for _, v in top[:n]):+,.0f}" for n in (1, 3, 5)])
    eq = pk = dd = 0
    for x in good: eq += day[x]; pk = max(pk, eq); dd = min(dd, eq - pk)
    se = st.stdev(day.values()) * len(day) ** .5
    print(f"largest fall from a high {dd:+,.0f} | per-day mean {st.mean(day.values()):+,.0f}, t = {net / se:.2f}")
    print("exits:", {k: (n, round(sum(t['net'] for t in allT if t['why'] == k))) for k, n in collections.Counter(t["why"] for t in allT).most_common()})
    print("side:", {o: (sum(t['ot'] == o for t in allT), round(sum(t['net'] for t in allT if t['ot'] == o))) for o in ("CE", "PE")})
    for x in ("2026-12-08", "2026-12-15"):
        print(x, "test:", [(t["e"], f"{t['k']:.0f}{t['ot']}", t["ep"], t["xp"], round(t["net"])) for t in R.get(x, [])])
    json.dump(R, open(H + "/trades_2026.json", "w"), indent=1)
