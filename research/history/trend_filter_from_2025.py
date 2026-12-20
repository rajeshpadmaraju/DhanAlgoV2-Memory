"""S8 and S12 trades of 2026 (the 16 Dec retest, real engine on the 1-minute option history), kept only when the
1-minute trend agrees: CE when EMA20 > EMA50 and EMA50 > SMA200, PE when both are below. Indicator values of the last
FINISHED 1-minute candle before the entry (no look-ahead)."""
import json, pickle, sys, urllib.request, datetime as dt, statistics as st
from collections import defaultdict

PKL = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/retest.pkl"
url = "http://localhost:8000/api/v1/market/nifty-history?tf=1m&start=2024-12-01"
req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
candles = json.load(urllib.request.urlopen(req, timeout=120))["candles"]
times = [c["time"] for c in candles]; closes = [c["close"] for c in candles]

def ema(v, n):
    out = [None] * len(v); k = 2 / (n + 1); s = sum(v[:n]) / n; out[n - 1] = s
    for i in range(n, len(v)):
        s = v[i] * k + s * (1 - k); out[i] = s
    return out
def sma(v, n):
    out, run = [None] * len(v), 0.0
    for i, x in enumerate(v):
        run += x
        if i >= n: run -= v[i - n]
        if i >= n - 1: out[i] = run / n
    return out
e20, e50, s200 = ema(closes, 20), ema(closes, 50), sma(closes, 200)
at = {t: i for i, t in enumerate(times)}

def trend(entry_iso):
    """'up', 'down' or 'mixed' from the last finished minute before the entry (chart time = IST written as UTC)."""
    e = dt.datetime.fromisoformat(entry_iso)
    chart = int(e.replace(tzinfo=dt.timezone.utc).timestamp())          # IST wall clock as chart time
    minute = chart // 60 * 60 - 60                                         # the candle that finished before the entry
    i = at.get(minute)
    while i is None and minute > chart - 3600:                             # (a gap in the data: the one before)
        minute -= 60; i = at.get(minute)
    if i is None or None in (e20[i], e50[i], s200[i]):
        return "none", None
    a, b = e20[i] > e50[i], e50[i] > s200[i]
    return ("up" if a and b else "down" if not a and not b else "mixed"), i

r = pickle.load(open(PKL, "rb"))
rows = []
for day, (trades, _) in r.items():
    if not day.startswith("2026"):
        continue
    for t in trades:
        if t["s"] in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
            tr, i = trend(t["e"])
            want = "up" if t["ot"] == "CE" else "down"
            rows.append(t | {"trend": tr, "agree": tr == want, "against": tr in ("up", "down") and tr != want, "day": day})

def line(name, xs):
    if not xs:
        return f"{name:34s} {0:5d} trades"
    net = [x["net"] for x in xs]; n = len(net); wins = sum(1 for v in net if v > 0)
    sd = st.pstdev(net) if n > 1 else 0
    tstat = (st.mean(net) / (sd / n ** 0.5)) if sd else 0
    days = len({x["day"] for x in xs})
    return (f"{name:34s} {n:5d} trades  {wins/n:5.1%} won  net {sum(net):>12,.0f}  per trade {st.mean(net):>8,.0f}  "
            f"t {tstat:5.1f}  on {days} days")

missing = sum(1 for x in rows if x["trend"] == "none")
print(f"NIFTY 1m candles {len(candles):,} ({dt.datetime.utcfromtimestamp(times[0]):%d %b %Y} .. {dt.datetime.utcfromtimestamp(times[-1]):%d %b %Y}); trades without a trend reading: {missing}\n")
for s in ("S8_ADAPTIVE", "S12_SNAP_BACK", "both"):
    xs = [x for x in rows if s == "both" or x["s"] == s]
    print(f"== {s} (2026, 1 Jan - 15 Dec; 10 lots = 650 qty, after charges) ==")
    print(line("all trades (as built)", xs))
    print(line("TAKEN: signal agrees with both crosses", [x for x in xs if x["agree"]]))
    print(line("skipped: trend mixed", [x for x in xs if x["trend"] == "mixed"]))
    print(line("skipped: both crosses against it", [x for x in xs if x["against"]]))
    for side in ("CE", "PE"):
        print(line(f"  taken {side}", [x for x in xs if x["agree"] and x["ot"] == side]))
    print()

# variants: one cross only
def agree_one(x, which):
    i = trend(x["e"])[1]
    if i is None: return False
    up = (e20[i] > e50[i]) if which == "20/50" else (e50[i] > s200[i])
    return up == (x["ot"] == "CE")
print("== Variants (S8 + S12 together) ==")
print(line("only EMA20/EMA50 agrees", [x for x in rows if agree_one(x, "20/50")]))
print(line("only EMA50/SMA200 agrees", [x for x in rows if agree_one(x, "50/200")]))
print(line("both agree (your rule)", [x for x in rows if x["agree"]]))
print()

print("== Month by month: your rule (taken) vs all, net ₹ ==")
by = defaultdict(lambda: defaultdict(float)); cnt = defaultdict(lambda: defaultdict(int))
for x in rows:
    m = x["day"][:7]
    for k, ok in (("S8 all", x["s"] == "S8_ADAPTIVE"), ("S8 taken", x["s"] == "S8_ADAPTIVE" and x["agree"]),
                  ("S12 all", x["s"] == "S12_SNAP_BACK"), ("S12 taken", x["s"] == "S12_SNAP_BACK" and x["agree"])):
        if ok: by[m][k] += x["net"]; cnt[m][k] += 1
cols = ("S8 all", "S8 taken", "S12 all", "S12 taken")
print("month    " + "".join(f"{c:>20s}" for c in cols))
for m in sorted(by):
    print(m + "  " + "".join(f"{by[m][c]:>13,.0f} ({cnt[m][c]:3d})" for c in cols))
pos = sum(1 for m in by if by[m]["S8 taken"] > 0), sum(1 for m in by if by[m]["S12 taken"] > 0)
print(f"months positive with your rule: S8 {pos[0]} of {len(by)}, S12 {pos[1]} of {len(by)}")

# exit reasons of the taken trades
print("\n== Why the TAKEN trades ended ==")
for s in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
    why = defaultdict(lambda: [0, 0.0])
    for x in rows:
        if x["s"] == s and x["agree"]:
            why[x["why"]][0] += 1; why[x["why"]][1] += x["net"]
    print(s, ", ".join(f"{k} {v[0]} ({v[1]:,.0f})" for k, v in sorted(why.items(), key=lambda kv: -kv[1][0])))
pickle.dump(rows, open("/private/tmp/claude-501/s/360555810552/scratchpad/trend_filter_rows.pkl", "wb"))
