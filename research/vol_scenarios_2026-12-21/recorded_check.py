"""The expiry-day short straddle on our OWN recorded expiry days (8 and 15 Dec 2026): sold at the recorded BID, bought
back at the recorded ASK, stop seen on every recorded tick of the leg (else on the 30 s chain) and filled at the ask of
the next chain snapshot. Against the 1-minute history backtest of the same days."""
import json, gzip, bisect, pickle, datetime as dt
REC = "/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/recordings"; QTY = 650
from extract import charges
H = pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/vol_expiry_robust.pkl", "rb"))
sec = lambda ts: dt.datetime.fromisoformat(ts).timestamp()
hms = lambda t: dt.datetime.fromtimestamp(t, dt.timezone(dt.timedelta(hours=5.5))).strftime("%H:%M:%S")
def run(day, entry="09:20:00", stop=.25, exit_="15:10:00", show=True):
    snaps = [json.loads(l) for l in open(f"{REC}/snapshots-{day}.jsonl")]
    assert snaps[0]["expiry"] == day, (day, snaps[0]["expiry"])
    T = [sec(s["ts"]) for s in snaps]; at = lambda hm: sec(f"{day}T{hm}+05:30")
    i0 = bisect.bisect_left(T, at(entry)); s0 = snaps[i0]; K = round(s0["spot"] / 50) * 50
    row = lambda s: next(p for p in s["points"] if p["strike"] == K)
    p0 = row(s0); sids = {"CE": p0["ce_sid"], "PE": p0["pe_sid"]}
    ticks = {v: [] for v in sids.values()}
    with gzip.open(f"{REC}/ticks-{day}.csv.gz", "rt") as f:
        next(f)
        for l in f:
            a = l.split(",", 3)
            if a[1] in ticks: ticks[a[1]].append((int(a[0]) / 1000, float(a[2])))
    ix = bisect.bisect_left(T, at(exit_)); buy = sell = 0.0; legs = []
    for typ in ("CE", "PE"):
        k = typ.lower(); sold = p0[f"{k}_bid"]; ltp0 = p0[f"{k}_ltp"]; lvl = sold * (1 + stop); sell += sold
        hit = None
        tk = [x for x in ticks[sids[typ]] if T[i0] < x[0] <= T[ix]]
        src = "ticks" if len(tk) > 200 else "30 s chain"
        if src == "ticks": hit = next(((t, p) for t, p in tk if p >= lvl), None)
        else: hit = next(((T[j], row(snaps[j])[f"{k}_ltp"]) for j in range(i0 + 1, ix + 1) if row(snaps[j])[f"{k}_ltp"] >= lvl), None)
        if hit:
            j = min(bisect.bisect_left(T, hit[0]), ix); px = max(row(snaps[j])[f"{k}_ask"], hit[1]); when = T[j]
            legs.append(f"{typ}: sold {sold:.2f} (LTP {ltp0:.2f}, ask {p0[k+'_ask']:.2f}); stop {lvl:.2f} touched {hms(hit[0])} at {hit[1]:.2f} ({src}); bought back {px:.2f} at {hms(when)} = {(px/lvl-1):+.1%} past the stop; leg {(sold-px)*QTY:+,.0f}")
        else:
            px = row(snaps[ix])[f"{k}_ask"]
            legs.append(f"{typ}: sold {sold:.2f} (LTP {ltp0:.2f}, ask {p0[k+'_ask']:.2f}); no stop ({src}, {len(tk)} ticks); bought back {px:.2f} at {hms(T[ix])}; leg {(sold-px)*QTY:+,.0f}")
        buy += px
    net = (sell - buy) * QTY - charges(buy * QTY, sell * QTY, 4)
    if show:
        print(f"{day}: entry {hms(T[i0])}, NIFTY {s0['spot']:.2f}, strike {K}, straddle {sell:.2f} = {sell/s0['spot']:.2%} of NIFTY, spread CE {p0['ce_ask']-p0['ce_bid']:.2f} PE {p0['pe_ask']-p0['pe_bid']:.2f}")
        for l in legs: print("   " + l)
        print(f"   NET on our recording (650 qty, after charges): {net:+,.0f}")
        h = H.get(day, {})
        print("   1-minute history backtest, same day: " + ", ".join(f"{w} {h[(560, stop, m, 910)][0]:+,.0f}" for m, w in (("level", "stop at its price"), ("next", "next minute's close"), ("high", "minute's high")) if (560, stop, m, 910) in h))
    return net
for d in ("2026-12-08", "2026-12-15"): run(d); print()
print("Other entry times and stops on the recorded days (net ₹):")
for e in ("09:20:00", "09:30:00", "09:45:00", "10:00:00"):
    print(f"  entry {e[:5]}: " + " | ".join(f"stop {int(s*100)}%: " + " / ".join(f"{run(d, e, s, show=False):+,.0f}" for d in ("2026-12-08", "2026-12-15")) for s in (.20, .25, .30)) + "   (8 Dec / 15 Dec)")
