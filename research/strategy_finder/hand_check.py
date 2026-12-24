"""Five 2025 trades of each finalist, worked out again from the raw candle and option files with separate code
(no function of data.py or simulate.py is used for the expected values)."""
import csv, gzip, json, os, random, statistics as st, sys, datetime as dt
import finder as F, simulate as S
from ideas import bollinger as BB
from app.modules.strategies.charges import compute_charges

B = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server"
one = {}
for y in (2024, 2025):
    with gzip.open(f"{B}/nifty/nifty-1m-{y}.csv.gz", "rt") as fh:
        for r in csv.DictReader(fh):
            if int(r["ts"]) >= 1733011200:                                  # 1 Dec 2024
                one[int(r["ts"])] = float(r["close"])
stamp = lambda day, m: int(dt.datetime.fromisoformat(day + "T09:15:00+00:00").timestamp()) + m * 60   # noqa: E731


def closes(tf):
    last = {}
    for ts in sorted(one):
        last[ts // (tf * 60)] = one[ts]                                       # the last minute's close of each candle
    return last, sorted(last)


def bands(tf, key, w):
    last, keys = CL[tf]
    i = keys.index(key)
    v = [last[k] for k in keys[i - 19:i + 1]]
    m, s = sum(v) / 20, st.pstdev(v)
    return last[key], m, m + w * s, m - w * s, i


CL = {tf: closes(tf) for tf in (3, 5, 15)}
P = F.load(*F.FIND); F.price(P, S.SLIP); P.skew_cut = F.skew_cut(P)
fin = json.load(open("finalists-bollinger.json"))["finalists"]
random.seed(7); bad = 0
for n, x in enumerate(fin, 1):
    (sig, tf, w), ex = x["setting"], x["exit"]
    s, d, t, side, net, out = F.detail(BB, P, tuple(x["setting"]), tuple(x["partners"]), ex)
    print(f"{n}. {x['rule']}")
    for j in sorted(random.sample(range(len(d)), 5)):
        day, m, sd, q = P.days[d[j]], int(t[j]), ("CE", "PE")[side[j]], int(out[j])
        key = stamp(day, m) // (tf * 60); keys = CL[tf][1]
        c, mid, up, lo, i = bands(tf, key, w); c1, _, u1, l1, _ = bands(tf, keys[i - 1], w); c2, _, u2, l2, _ = bands(tf, keys[i - 2], w)
        call = {"re-entry": c1 < l1 and lo <= c <= up, "band walk": c > up and c1 > u1 and not c2 > u2, "squeeze breakout": c > up and not c1 > u1}[sig]
        put = {"re-entry": c1 > u1 and lo <= c <= up, "band walk": c < lo and c1 < l1 and not c2 < l2, "squeeze breakout": c < lo and not c1 < l1}[sig]
        ok_sig = call if sd == "CE" else put
        k = round(one[stamp(day, m)] / 50) * 50
        with gzip.open(f"{B}/history/nifty_1m/{day}.csv.gz", "rt") as fh:
            o = {(int(r["ts"]) + 19800): (float(r["open"]), float(r["close"])) for r in csv.DictReader(fh) if r["type"] == sd and float(r["strike"]) == k}
        buy = o[stamp(day, m + 1)][0]
        if ex == "30m":
            want = min(m + 31, 355)
        elif ex == "trail20":
            peak, want = buy, 355
            for a in range(m + 1, 355):
                if stamp(day, a) in o:
                    peak = max(peak, o[stamp(day, a)][1])
                    if o[stamp(day, a)][1] <= .8 * peak:
                        want = a + 1; break
        else:                                                                 # the middle band
            want = 355
            for a in range(m + tf, 355, tf):
                cc, mm, *_ = bands(tf, stamp(day, a) // (tf * 60), w)
                if (cc - mm) * (c - mid) < 0:
                    want = a + 1; break
        px = o.get(stamp(day, want))
        if px is None:
            print(f"   {day}: strike {k} has no price at the exit minute (outside Dhan's window): net not re-checked"); continue
        b, v = (buy + max(.05, buy * .005)) * 650, (px[0] - max(.05, px[0] * .005)) * 650
        mine = v - b - compute_charges(b, v, 2)["total"]
        ok = ok_sig and want == q and abs(mine - net[j]) < 1
        bad += not ok
        hm = lambda a: f"{(a + 555) // 60:02d}:{(a + 555) % 60:02d}"             # noqa: E731
        print(f"   {'ok ' if ok else 'BAD'} {day} {hm(m + 1)}-{hm(q)} {k} {sd} {buy:.2f} -> {px[0]:.2f}  net {net[j]:+,.0f} (by hand {mine:+,.0f}); close {c:.1f}, bands {lo:.1f} / {mid:.1f} / {up:.1f}")
print("all agree" if not bad else f"{bad} DO NOT AGREE")
