"""S8 and S12 on our own recorded days (3-18 Dec 2026) with the rule: the EMA50/SMA200 cross on 1-minute NIFTY happened
TODAY between 10:00 and 14:30, before the signal, on the signal's side (CE after an up-cross, PE after a down-cross).
Trades: 3-10 Dec (and S12 3-14 Dec) the real engine on our recordings (limits10.pkl / same engine as paper); from
11 Dec (S8) and 15 Dec (S12) the server's own paper trades. 10 lots = 650 qty, after charges."""
import json, glob, pickle, urllib.request, datetime as dt
from collections import defaultdict
SC = "/private/tmp/claude-501/s/360555810552/scratchpad"
c = json.load(urllib.request.urlopen(urllib.request.Request(
    "http://localhost:8000/api/v1/market/nifty-history?tf=1m&start=2026-11-01", headers={"Accept-Encoding": "identity"}), timeout=120))["candles"]
T = [x["time"] for x in c]; C = [x["close"] for x in c]
def ema(v, n):
    o = [None]*len(v); k = 2/(n+1); s = sum(v[:n])/n; o[n-1] = s
    for i in range(n, len(v)): s = v[i]*k + s*(1-k); o[i] = s
    return o
def sma(v, n):
    o, r = [None]*len(v), 0.0
    for i, x in enumerate(v):
        r += x
        if i >= n: r -= v[i-n]
        if i >= n-1: o[i] = r/n
    return o
E50, S200 = ema(C, 50), sma(C, 200)
AT = {t: i for i, t in enumerate(T)}
hm = lambda i: dt.datetime.utcfromtimestamp(T[i]).strftime("%H:%M")
dayof = lambda i: dt.datetime.utcfromtimestamp(T[i]).date().isoformat()

def check(day, entry_hms, side):
    """(decision, why, gap, cross text) from the last finished minute before the entry."""
    e = dt.datetime.fromisoformat(f"{day}T{entry_hms}")
    i = AT.get(int(e.replace(tzinfo=dt.timezone.utc).timestamp()) // 60 * 60 - 60)
    gap = E50[i] - S200[i]
    up = gap > 0
    j = i
    while j > 0 and (E50[j-1] > S200[j-1]) == up:
        j -= 1                                                    # j = the minute the current side began (the last cross)
    when = f"{'up' if up else 'down'} {hm(j)}" + ("" if dayof(j) == day else f" ({dayof(j)[8:]} Dec)")
    want = side == "CE"
    if up != want:
        return "skip", "cross against the signal", gap, when
    if dayof(j) != day:
        return "skip", "no cross today", gap, when
    if not "10:00" <= hm(j) < "14:30":
        return "skip", "cross outside 10:00-14:30", gap, when
    return "TAKE", "cross today, same side", gap, when

Z = pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/limits10.pkl", "rb"))
eng = {k[0]: v for k, v in Z.items() if k[1] is None and k[2] is None and k[3] is None}
srv = {f[-15:-5]: json.load(open(f)) for f in sorted(glob.glob("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/cross_rule_recorded_days_2026-12-21/server_trades/trades-*.json"))}
rows = []
for day in sorted(set(eng) | set(srv)):
    if day < "2026-12-03":
        continue
    for s, live_from in (("S8_ADAPTIVE", "2026-12-11"), ("S12_SNAP_BACK", "2026-12-15")):
        if day >= live_from:
            src = "paper"
            ts = [(x["entry_time"][11:19], int(x["strike"]), x["option_type"], x["quantity"], x["entry_price"], x["exit_time"][11:19],
                   x["exit_price"], x["exit_reason"], x["net_pnl"]) for x in srv.get(day, []) if x["strategy"] == s]
        else:
            src = "engine"
            ts = [(t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[9]) for t in eng.get(day, []) if t[0] == s]
        for e, k, ot, q, ep, xt, xp, why, net in ts:
            dec, reason, gap, cross = check(day, e, ot)
            rows.append(dict(day=day, s=s, src=src, e=e, k=k, ot=ot, q=q, ep=ep, xt=xt, xp=xp, why=why, net=net, dec=dec, reason=reason, gap=gap, cross=cross))

code = {"S8_ADAPTIVE": "S8", "S12_SNAP_BACK": "S12"}
print("TRADES")
print("| Day | Time | Str | Option | Buy → Sell | Exit | Net ₹ | EMA50−SMA200 | Last cross | Rule |")
print("|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(rows, key=lambda r: (r["day"], r["e"])):
    d = dt.date.fromisoformat(r["day"]).strftime("%d %b %a")
    rule = "**TAKE**" if r["dec"] == "TAKE" else f"skip: {r['reason']}"
    print(f"| {d} | {r['e'][:5]} | {code[r['s']]}{'' if r['src']=='paper' else '*'} | {r['k']} {r['ot']} | {r['ep']:.2f} → {r['xp']:.2f} ({r['xt'][:5]}) | {r['why']} | {r['net']:+,.0f} | {r['gap']:+.1f} | {r['cross']} | {rule} |")

print("\nDAYS")
print("| Day | S8 all | S8 rule | S12 all | S12 rule | Both, all | Both, rule |")
print("|---|---|---|---|---|---|---|")
tot = defaultdict(lambda: [0, 0.0])
for day in sorted({r["day"] for r in rows} | set(d for d in eng if d >= "2026-12-03")):
    cells = []
    for s in ("S8_ADAPTIVE", "S12_SNAP_BACK", None):
        for take in (False, True):
            xs = [r for r in rows if r["day"] == day and (s is None or r["s"] == s) and (not take or r["dec"] == "TAKE")]
            n, v = len(xs), sum(r["net"] for r in xs)
            tot[(s, take)][0] += n; tot[(s, take)][1] += v
            cells.append(f"{v:+,.0f} ({n})" if n else "—")
    print(f"| {dt.date.fromisoformat(day):%d %b %a} | " + " | ".join(cells) + " |")
print("| **Total** | " + " | ".join(f"**{tot[(s,t)][1]:+,.0f} ({tot[(s,t)][0]})**" for s in ("S8_ADAPTIVE", "S12_SNAP_BACK", None) for t in (False, True)) + " |")

print("\nSUMMARY")
for s in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
    xs = [r for r in rows if r["s"] == s]; tk = [r for r in xs if r["dec"] == "TAKE"]; sk = [r for r in xs if r["dec"] != "TAKE"]
    w = lambda ys: f"{len(ys)} trades, {sum(r['net']>0 for r in ys)} won, net {sum(r['net'] for r in ys):+,.0f}" + (f", {sum(r['net'] for r in ys)/len(ys):+,.0f} each" if ys else "")
    print(f"{code[s]}: all {w(xs)} | TAKEN {w(tk)} | skipped {w(sk)}")
    why = defaultdict(lambda: [0, 0.0])
    for r in sk: why[r["reason"]][0] += 1; why[r["reason"]][1] += r["net"]
    print("   skipped because: " + "; ".join(f"{k} {v[0]} ({v[1]:+,.0f})" for k, v in why.items()))
pickle.dump(rows, open("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/cross_rule_recorded_days_2026-12-21/rows.pkl", "wb"))
