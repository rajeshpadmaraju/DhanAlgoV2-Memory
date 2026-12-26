"""The finalists on our own recorded days (3-21 Dec 2026): NIFTY candles from the store, bought at the recorded ASK and
sold at the recorded BID of the first 30 s chain in the fill minute, highs and closes from the recorded ticks. No slippage
is added (the spread is in the prices). The same days on the 1-minute history (to 15 Dec) are shown beside it."""
import bisect, csv, gzip, json, os, sys, datetime as dt
from types import SimpleNamespace
import numpy as np
import data as D
import simulate as S
import finder as F

sys.path.insert(0, os.path.join(os.path.dirname(D.HERE), "pdh_pdl_2026-12-22"))
FIRST, LAST = "2026-12-03", "2026-12-24"


def minute(ts):
    t = dt.datetime.fromisoformat(ts)
    return t.hour * 60 + t.minute - 555


def recorded_day(snap_path, tick_path):
    """(Day-like object for option_reads, get() for price_day, expiry)."""
    snaps = [json.loads(x) for x in open(snap_path)]
    snaps = [s for s in snaps if 0 <= minute(s["ts"]) < 375]
    K = np.array(sorted({p["strike"] for s in snaps for p in s["points"]}))
    ix = {k: i for i, k in enumerate(K)}
    A = {n: np.full((375, len(K), 2), np.nan) for n in ("ask", "bid", "O", "H", "L", "C", "OI", "IV")}
    sid = {}
    for s in snaps:
        m = minute(s["ts"])
        for p in s["points"]:
            i = ix[p["strike"]]
            for sd, a in enumerate(("ce", "pe")):
                sid[str(p[a + "_sid"])] = (i, sd)
                if np.isnan(A["ask"][m, i, sd]):                       # the first chain of the minute
                    A["ask"][m, i, sd], A["bid"][m, i, sd] = p[a + "_ask"] or np.nan, p[a + "_bid"] or np.nan
                v = p[a + "_ltp"] or np.nan
                A["C"][m, i, sd], A["OI"][m, i, sd], A["IV"][m, i, sd] = v, p[a + "_oi"], p[a + "_iv"]
                A["H"][m, i, sd] = np.fmax(A["H"][m, i, sd], v)
    with gzip.open(tick_path, "rt") as fh:
        r = csv.reader(fh); next(r)
        for recv, s, ltp, *_ in r:
            if s in sid:
                m = int((int(recv) / 1000 + 19800) % 86400 // 60) - 555
                if 0 <= m < 375:
                    i, sd = sid[s]; v = float(ltp)
                    A["C"][m, i, sd] = v; A["H"][m, i, sd] = np.fmax(A["H"][m, i, sd], v)
    z = SimpleNamespace(K=K, ki=lambda k: ix.get(float(k)), exp=snaps[0]["expiry"], **{n: A[n] for n in ("O", "H", "L", "C", "OI", "IV")})

    def carry(v, back=False):
        """Fill gaps: fills use the next chain (as a real order would), prices the last one."""
        v = v[::-1] if back else v
        i = np.maximum.accumulate(np.where(np.isnan(v), 0, np.arange(375)))
        v = v[i]
        return v[::-1] if back else v

    def get(k, sd):
        i = ix.get(float(k))
        if i is None:
            return None
        c = carry(A["C"][:, i, sd])
        return dict(ask=carry(A["ask"][:, i, sd], True), bid=carry(A["bid"][:, i, sd], True),
                    high=np.where(np.isnan(A["H"][:, i, sd]), c, A["H"][:, i, sd]), close=c)
    return z, get


def period(idea=None):
    from run import files
    sn, tk = files("snapshots", ".jsonl"), files("ticks", ".csv.gz")
    P = F.frame(FIRST, LAST, "2026-11-01", lambda x: x in sn and x in tk, idea)
    rows = []
    for i, x in enumerate(P.days):
        z, get = recorded_day(sn[x], tk[x])
        out = S.price_day(get, P.close[i], F.mids(P, i))
        out["flow"], out["wall"], out["skew"] = D.option_reads(z, P.close[i])
        out["expiry"] = z.exp == x
        rows.append(out)
    F.attach(P, rows)
    F.finish(P, idea)
    return P


def main(idea):
    f = f"{F.HERE}/results-{idea.NAME}.json"
    r = json.load(open(f))                                              # written by `check`: December comes last
    os.environ["FINDER_2026"] = os.environ["R_UNLOCK_2026"] = "1"
    P, H = period(idea), F.load(FIRST, "2026-12-15", idea)
    F.price(P, 0.0); F.price(H, S.SLIP)
    P.skew_cut = H.skew_cut = r["skew_cut"]
    r["recorded_span"] = [P.days[0], P.days[-1]]
    r["recorded_days"], hm = len(P.days), lambda m: f"{(m + 555) // 60:02d}:{(m + 555) % 60:02d}"
    print(f"recorded days: {len(P.days)} ({P.days[0]} to {P.days[-1]}); on the history: {len(H.days)}")
    for x in r["finalists"]:
        key = (tuple(x["setting"]), tuple(x["partners"]), x["exit"])
        s, d, t, side, net, ex = F.detail(idea, P, *key)
        hs, hd, ht, _, hn, _ = F.detail(idea, H, *key)
        same = np.array([P.days[i] <= H.days[-1] for i in d], bool)
        x["recorded"] = dict(n=s["n"], won=s["won"], net=s["net"], same_days_recorded=[int(same.sum()), float(net[same].sum())],
                             same_days_history=[hs["n"], hs["net"]],
                             trades=[dict(day=P.days[a], time=hm(b + 1), side="SELL" if x["setting"][0] in idea.SELL else ("CE", "PE")[c], net=round(float(n)), exit=hm(q))
                                     for a, b, c, n, q in zip(d, t, side, net, ex)])
        print(f"\n{x['rule']}\n   recorded: {s['n']} trades, {s['won']:.0%} won, net {s['net']:+,.0f}; to 15 Dec: recorded {same.sum()} trades {net[same].sum():+,.0f}, history {hs['n']} trades {hs['net']:+,.0f}")
        for y in x["recorded"]["trades"]:
            print(f"      {y['day']} {y['time']}-{y['exit']} {y['side']} {y['net']:+,}")
    json.dump(r, open(f, "w"), indent=1)
