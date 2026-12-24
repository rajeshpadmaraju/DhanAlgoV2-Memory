"""Every recorded-day trade of B1-B9 checked again from the raw 1-minute candle file and the recorded snapshots, with
separate code (numpy; nothing from b_bands.py): was the entry rule true on the candle that had just closed, and was the
exit rule true when it sold. B6 and B7 entries (patterns) and the B8 / B9 option-chain part are not re-derived here."""
import csv, glob, gzip, json, os, pickle, datetime as dt
import numpy as np

B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
HERE = os.path.dirname(os.path.abspath(__file__))
T = pickle.load(open(f"{HERE}/recorded_trades.pkl", "rb"))
one = {}
with gzip.open(f"{B}/data/server/nifty/nifty-1m-2026.csv.gz", "rt") as fh:
    for r in csv.DictReader(fh):
        if int(r["ts"]) >= 1796083200:                                    # from 27 Nov 2026
            one[int(r["ts"])] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
ts = np.array(sorted(one)); v = np.array([one[t] for t in ts]); key = ts // 300
starts = np.unique(key) * 300
O = np.array([v[key == k][0, 0] for k in np.unique(key)]); H = np.array([v[key == k][:, 1].max() for k in np.unique(key)])
L = np.array([v[key == k][:, 2].min() for k in np.unique(key)]); C = np.array([v[key == k][-1, 3] for k in np.unique(key)])
win = np.lib.stride_tricks.sliding_window_view(C, 20)
MID = np.r_[np.full(19, np.nan), win.mean(1)]; SD = np.r_[np.full(19, np.nan), win.std(1)]
UP, LO, W = MID + 2 * SD, MID - 2 * SD, 4 * SD / MID
d = np.diff(C, prepend=C[0]); g, l = np.maximum(d, 0), np.maximum(-d, 0); RSI = np.full(len(C), np.nan)
ag, al = g[1:15].mean(), l[1:15].mean(); RSI[14] = 100 - 100 / (1 + ag / al)
for i in range(15, len(C)):
    ag, al = (ag * 13 + g[i]) / 14, (al * 13 + l[i]) / 14; RSI[i] = 100 - 100 / (1 + ag / al)
chart = lambda day, hms: int(dt.datetime.fromisoformat(f"{day}T{hms}+00:00").timestamp())      # noqa: E731
snaps = {}


def spot(day, hms):
    if day not in snaps:
        f = max((p for d_ in ("recordings", "server/recordings") for p in glob.glob(f"{B}/data/{d_}/snapshots-{day}.jsonl")), key=os.path.getsize)
        snaps[day] = {json.loads(x)["ts"][11:19]: json.loads(x)["spot"] for x in open(f)}
    return snaps[day][hms]


def squeezed(k): return W[k] <= W[k - 124:k].min()


def entry_ok(t, i):
    s, up = t["s"][:2], t["typ"] == "CE"
    a = (lambda k: C[k] > UP[k]) if up else (lambda k: C[k] < LO[k])       # a close outside on the trade's side
    opp = (lambda k: C[k] < LO[k]) if up else (lambda k: C[k] > UP[k])     # ...on the other side
    inside = LO[i] <= C[i] <= UP[i]
    if s == "B1": return a(i) and not a(i - 1) and any(squeezed(k) for k in range(i - 6, i))
    if s == "B2": return a(i) and a(i - 1) and not a(i - 2) and (MID[i] - MID[i - 3]) * (1 if up else -1) > 0
    if s in ("B3", "B9"): return opp(i - 1) and inside and t["stop"] == (min(L[i - 1], L[i]) if up else max(H[i - 1], H[i]))
    if s == "B4":
        neutral = MID[i - 1] - SD[i - 1] <= C[i - 1] <= MID[i - 1] + SD[i - 1]
        return neutral and (MID[i] + SD[i] < C[i] <= UP[i] if up else LO[i] <= C[i] < MID[i] - SD[i])
    if s == "B5":
        for k in range(i - 1, i - 4, -1):
            if up and L[k] <= LO[k] and RSI[k] <= 30: return C[i] > H[k] and all(C[j] <= H[k] for j in range(k + 1, i)) and t["stop"] == L[k:i + 1].min()
            if not up and H[k] >= UP[k] and RSI[k] >= 70: return C[i] < L[k] and all(C[j] >= L[k] for j in range(k + 1, i)) and t["stop"] == H[k:i + 1].max()
        return False
    if s == "B8": return a(i) and not a(i - 1)
    return None                                                            # B6, B7: not re-derived


def exit_ok(t):
    why, up, sg = t["reason"], t["typ"] == "CE", 1 if t["typ"] == "CE" else -1
    x = chart(t["day"], t["exit"]); i = int(np.searchsorted(starts, x - 300, side="right")) - 1       # last candle closed by then
    if x - (starts[i] + 300) < 60 and why != "band_close_exit": pass
    sp = spot(t["day"], t["exit"]) if t["exit"] in snaps.get(t["day"], {}) or spot(t["day"], t["entry"]) else None
    sp = snaps[t["day"]].get(t["exit"])
    if why == "time_exit": return t["exit"] >= "15:10:00"
    if why == "sl_premium": return t["p_out"] <= t["p_in"] * 0.70 * 1.001
    if why == "sl_spot": return sp is not None and (sp - t["stop"]) * sg < 0
    if why == "band_target":
        level = MID[i] if t["s"][:2] in ("B3", "B5", "B9") else (UP[i] if up else LO[i])
        if sp is not None and (sp - level) * sg >= 0: return True
        return sp is not None and (sp - (MID[i - 1] if t["s"][:2] in ("B3", "B5", "B9") else (UP[i - 1] if up else LO[i - 1]))) * sg >= 0   # the store's newest candle not in yet
    if why == "band_close_exit":
        line = MID[i] + sg * SD[i] if t["s"][:2] == "B4" else MID[i]
        return x - (starts[i] + 300) <= 90 and starts[i] + 300 > chart(t["day"], t["entry"]) and (C[i] - line) * sg < 0
    return None


bad = unchecked = 0
for t in sorted(T, key=lambda t: (t["s"], t["day"], t["entry"])):
    e = chart(t["day"], t["entry"]); i = int(np.searchsorted(starts, e - 300, side="right")) - 1
    fresh = 0 <= e - (starts[i] + 300) <= 90
    a, b = entry_ok(t, i), exit_ok(t)
    spot(t["day"], t["entry"])
    ok_spot = abs(snaps[t["day"]][t["entry"]] - t["spot"]) < 0.01 and t["strike"] == round(t["spot"] / 50) * 50
    flag = "ok " if fresh and ok_spot and a is not False and b is not False else "BAD"
    bad += flag == "BAD"; unchecked += a is None
    print(f"{flag} {t['s'][:2]} {t['day']} {t['entry']}-{t['exit']} {t['strike']:.0f}{t['typ']} {t['p_in']:7.2f}->{t['p_out']:7.2f} {t['net']:+8,.0f} {t['reason']:15} "
          f"entry {'rule true' if a else 'not re-derived' if a is None else 'RULE FALSE'}, exit {'true' if b else 'RULE FALSE' if b is False else '?'}; "
          f"close {C[i]:.1f} bands {LO[i]:.1f}/{MID[i]:.1f}/{UP[i]:.1f}")
print(f"\n{len(T)} trades: {bad} do not agree; {unchecked} entries (B6, B7) not re-derived")
