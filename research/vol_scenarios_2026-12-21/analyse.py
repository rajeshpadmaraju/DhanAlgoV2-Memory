"""Pass 2: the scenarios. Chosen on 2022-2024 ONLY (t >= 2 and positive in at least 2 of the 3 years, 40+ trades),
then scored on 2025 and 2026. Net rupees per trade, 650 qty, charges + 0.2% slippage per fill (0.5% as a stress test)."""
import pickle, statistics as st, random
from collections import defaultdict
D = pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/vol_scenarios.pkl", "rb"))
TIMES = (560, 600, 660, 780); HM = lambda m: f"{m//60:02d}:{m%60:02d}"
for i, x in enumerate(D):                                       # day-level history, known before the open
    prev = D[max(0, i - 20):i]
    ivs = [p["feats"][560]["iv"] for p in prev if 560 in p["feats"]]
    x["iv_med20"] = st.median(ivs) if len(ivs) >= 10 else None
    mv = [abs(p["close"] / p["open"] - 1) for p in prev[-10:]]; x["real10"] = st.mean(mv) if len(mv) >= 5 else None
    x["gap"] = (x["open"] / D[i - 1]["close"] - 1) if i else None
    x["prev_ret"] = (D[i - 1]["close"] / D[i - 1]["open"] - 1) if i else None
TRAIN = [x for x in D if x["day"] < "2025"]; Y = lambda x: x["day"][:4]
def tercile(vals):
    v = sorted(vals); return v[len(v) // 3], v[2 * len(v) // 3]
def stat(v):
    n = len(v)
    if n < 2: return (n, 0, 0, 0)
    m = st.mean(v); sd = st.pstdev(v); return (n, m, sum(a > 0 for a in v) / n, m / (sd / n ** .5) if sd else 0)
fmt = lambda s: f"{s[0]:4d} {s[1]:+7,.0f} {s[2]:4.0%} t{s[3]:+5.1f}"
S = []                                                         # (family, name, fn(day) -> outcome key or None)
def add(fam, name, fn): S.append((fam, name, fn))
# ── volatility: sell / buy the at-the-money straddle ────────────────────────────────────────────────
ss_keys = ["SS_560_660", "SS_560_780", "SS_560_910", "SS_560_910_stop25", "SS_560_910_stop40", "SS_560_910_pair30",
           "SS_600_910", "SS_600_910_stop25", "SS_660_910", "SS_660_910_stop25", "SS_780_910", "SS_780_910_stop25"]
ls_keys = ["LS_560_660", "LS_560_780", "LS_560_910", "LS_600_910", "LS_660_910", "LS_780_910"]
f560 = lambda x: x["feats"].get(560)
conds = {
  "every day": lambda x: True,
  "IV above its 20-day median": lambda x: x["iv_med20"] and f560(x) and f560(x)["iv"] > x["iv_med20"],
  "IV below its 20-day median": lambda x: x["iv_med20"] and f560(x) and f560(x)["iv"] < x["iv_med20"],
  "IV 10%+ above median": lambda x: x["iv_med20"] and f560(x) and f560(x)["iv"] > 1.1 * x["iv_med20"],
  "IV 10%+ below median": lambda x: x["iv_med20"] and f560(x) and f560(x)["iv"] < 0.9 * x["iv_med20"],
  "straddle prices more than 1.5x the usual day move": lambda x: x["real10"] and f560(x) and f560(x)["strad"] * 0.8 > 1.5 * x["real10"],
  "straddle prices less than the usual day move": lambda x: x["real10"] and f560(x) and f560(x)["strad"] * 0.8 < 1.0 * x["real10"],
  "expiry day": lambda x: x["dte"] == 0, "day before expiry": lambda x: x["dte"] == 1, "2+ days to expiry": lambda x: x["dte"] is not None and x["dte"] >= 2,
  "not expiry day": lambda x: x["dte"] != 0,
  "gap under 0.3%": lambda x: x["gap"] is not None and abs(x["gap"]) < .003, "gap over 0.5%": lambda x: x["gap"] is not None and abs(x["gap"]) > .005,
  "after a big day (1%+)": lambda x: x["prev_ret"] is not None and abs(x["prev_ret"]) > .01,
  "after a quiet day (<0.3%)": lambda x: x["prev_ret"] is not None and abs(x["prev_ret"]) < .003,
}
for cn, cf in conds.items():
    for k in ss_keys: add("sell straddle", f"SELL straddle {HM(int(k.split('_')[1]))}-{HM(int(k.split('_')[2]))}{' ' + k.split('_')[3] if k.count('_') > 2 else ''} | {cn}", (lambda x, k=k, cf=cf: k if cf(x) else None))
    for k in ls_keys: add("buy straddle", f"BUY straddle {HM(int(k.split('_')[1]))}-{HM(int(k.split('_')[2]))} | {cn}", (lambda x, k=k, cf=cf: k if cf(x) else None))
# ── direction from the option chain: buy the ATM CE or PE ───────────────────────────────────────────
VAR = ("eod", "h30", "h60", "st20tg40", "trail20")
feat_names = {"skew": "put IV minus call IV (skew)", "d_skew": "change in skew since 09:16", "d_iv": "change in IV since 09:16",
              "d_pcr": "change in put/call OI since 09:16", "pcr": "put/call OI ratio", "mv_open": "move since the open",
              "mv15": "last 15 minutes' move", "iv": "IV level"}
for t in TIMES:
    for fk, fname in feat_names.items():
        vals = [x["feats"][t][fk] for x in TRAIN if t in x["feats"] and x["feats"][t].get(fk) is not None]
        if len(vals) < 200: continue
        lo, hi = tercile(vals)
        for var in VAR:
            for sign, word in ((1, "high -> CE, low -> PE"), (-1, "high -> PE, low -> CE")):
                def fn(x, t=t, fk=fk, lo=lo, hi=hi, var=var, sign=sign):
                    f = x["feats"].get(t); v = f.get(fk) if f else None
                    if v is None: return None
                    side = 1 if v > hi else -1 if v < lo else 0
                    if not side: return None
                    return f"L{'CE' if side * sign > 0 else 'PE'}_{t}_{var}"
                add("direction", f"{HM(t)} {fname}: {word}, exit {var}", fn)
    gap_fn = lambda x, t=t, var="eod", sign=1: None
    for var in VAR:
        for sign, word in ((1, "follow"), (-1, "fade")):
            add("direction", f"{HM(t)} gap over 0.3%: {word}, exit {var}",
                (lambda x, t=t, var=var, sign=sign: None if x["gap"] is None or abs(x["gap"]) < .003 or t not in x["feats"] else f"L{'CE' if x['gap'] * sign > 0 else 'PE'}_{t}_{var}"))
def run(fn, days, slip=0.002):
    return [x["out"][(k, slip)] for x in days if (k := fn(x)) and (k, slip) in x["out"]]
print(f"days: 2022-24 {len(TRAIN)}, 2025 {sum(Y(x)=='2025' for x in D)}, 2026 {sum(Y(x)=='2026' for x in D)}; scenarios: {len(S)} "
      f"({sum(f=='sell straddle' for f,_,_ in S)} sell straddle, {sum(f=='buy straddle' for f,_,_ in S)} buy straddle, {sum(f=='direction' for f,_,_ in S)} direction)\n")
print("== 0. THE PLAIN ONES, year by year (trades, ₹ per trade, won, t) ==")
for name in ("SELL straddle 09:20-15:10 | every day", "SELL straddle 09:20-15:10 stop25 | every day", "SELL straddle 09:20-15:10 pair30 | every day",
             "BUY straddle 09:20-15:10 | every day", "SELL straddle 13:00-15:10 | every day", "SELL straddle 09:20-11:00 | every day"):
    fn = next(f for _, n, f in S if n == name)
    print(f"{name:48s} " + " | ".join(f"{y} {fmt(stat(run(fn, [x for x in D if Y(x) == y])))}" for y in ("2022", "2023", "2024", "2025", "2026")))
picked = []
for fam, name, fn in S:
    tr = run(fn, TRAIN); a = stat(tr)
    if a[0] < 40: continue
    yrs = [stat(run(fn, [x for x in TRAIN if Y(x) == y]))[1] for y in ("2022", "2023", "2024")]
    if a[3] >= 2.0 and sum(v > 0 for v in yrs) >= 2: picked.append((fam, name, fn, a))
print(f"\n== 1. CHOSEN ON 2022-2024 (t >= 2, positive in 2+ of the 3 years): {len(picked)} of {len(S)} scenarios ==")
print("   (by luck alone about", round(len(S) * 0.023), "would reach t >= 2)")
rowsout = []
for fam, name, fn, a in picked:
    b, c = stat(run(fn, [x for x in D if Y(x) == "2025"])), stat(run(fn, [x for x in D if Y(x) == "2026"]))
    hard = stat(run(fn, [x for x in D if Y(x) >= "2025"], 0.005))
    rowsout.append((fam, name, a, b, c, hard, fn))
ok = [r for r in rowsout if r[3][1] > 0 and r[4][1] > 0]
print(f"   positive in BOTH 2025 and 2026: {len(ok)} of {len(picked)}; also positive at 0.5% slippage: {sum(r[5][1] > 0 for r in ok)}")
for fam in ("sell straddle", "buy straddle", "direction"):
    rs = [r for r in rowsout if r[0] == fam]
    print(f"\n-- {fam}: {len(rs)} chosen, {sum(r[3][1] > 0 and r[4][1] > 0 for r in rs)} hold in both later years --")
    for r in sorted(rs, key=lambda r: -min(r[3][3], r[4][3]))[:14]:
        print(f"  {r[1]:78s} | 22-24 {fmt(r[2])} | 2025 {fmt(r[3])} | 2026 {fmt(r[4])} | 25-26 @0.5% {r[5][1]:+7,.0f}")
print("\n== 2. THE SURVIVORS IN DETAIL (positive 2025 and 2026, t >= 1 in each) ==")
best = [r for r in ok if r[3][3] >= 1 and r[4][3] >= 1]
print(len(best), "scenarios")
for r in sorted(best, key=lambda r: -(r[3][3] + r[4][3]))[:10]:
    fn = r[6]; print(" ", r[1])
    for y in ("2022", "2023", "2024", "2025", "2026"):
        v = run(fn, [x for x in D if Y(x) == y]); s = stat(v)
        print(f"     {y}: {fmt(s)}  total {sum(v):+10,.0f}  worst {min(v):+9,.0f}  best {max(v):+9,.0f}")
    v = run(fn, [x for x in D if Y(x) >= "2025"]); q = defaultdict(float)
    for x in D:
        if Y(x) >= "2025" and (k := fn(x)) and (k, .002) in x["out"]: q[x["day"][:4] + "Q" + str((int(x["day"][5:7]) - 1) // 3 + 1)] += x["out"][(k, .002)]
    print(f"     2025-26 quarters positive: {sum(v > 0 for v in q.values())} of {len(q)}; at 0.5% slippage per trade {r[5][1]:+,.0f}")
pickle.dump([(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rowsout], open("picked.pkl", "wb"))
