"""S8's fades on the 10 recorded days: the five entry checks at each buy, then which levels and combinations went with profit. V2's fades as a cross-check."""
import sys, io, contextlib, itertools; sys.path.insert(0, __file__.rsplit("/", 1)[0])
with contextlib.redirect_stdout(io.StringIO()): import audit
from audit import *
HERE = __file__.rsplit("/", 1)[0]
def rows_of(per): return [(d, t, feats(d, t)) for d in D for t in per[d] if "MOMO" not in t.signal_type]
s8 = rows_of(b.s8_days(0)); v2 = rows_of(lib.all_days(V2, day_stop=0))
def hold(f): return f"{f['ups']} up, {f['downs']} down"
print("## every S8 fade (10 lots, net; day stop off so that later trades of a stopped day are seen too)")
print("day   time  option   play   strength dist  holding        2min     2min%  10min%  PCRstep  result")
md = ["| Day | Time | Option | Market | Strength | Points away | Holding | 2 min | 10 min | PCR step | Net |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for d, t, f in s8:
    pcr = "above 1.0" if f["pcr_by_level"] and t.option_type.value == "CE" else ("below 0.9" if f["pcr_by_level"] else f"{f['pcr_step']:+.3f}") + ("*" if f["pcr_window_moved"] else "")
    play = "quiet" if "QUIET" in t.signal_type else "moving"
    print(f"{d[5:]} {t.entry_time[11:16]} {t.strike:.0f}{t.option_type.value} {play:6s} {f['wis']:.2f}    {f['dist']:3.0f}  {hold(f):13s} {f['wall_d2']:+8,} {f['wall_d2_pct']:+5.1f}% {f['wall_d10_pct'] if f['wall_d10_pct'] is not None else float('nan'):+6.1f}% {pcr:>9s} {t.net_pnl:+8,.0f}")
    md.append(f"| {int(d[8:])} Dec | {t.entry_time[11:16]} | {t.strike:.0f} {t.option_type.value} | {play} | {f['wis']:.2f} | {f['dist']:.0f} | {hold(f)} | {f['wall_d2']:+,} | {f['wall_d10_pct']:+.1f}% | {pcr} | {t.net_pnl:+,.0f} |" if f['wall_d10_pct'] is not None else f"| {int(d[8:])} Dec | {t.entry_time[11:16]} | {t.strike:.0f} {t.option_type.value} | {play} | {f['wis']:.2f} | {f['dist']:.0f} | {hold(f)} | {f['wall_d2']:+,} | n/a | {pcr} | {t.net_pnl:+,.0f} |")
open(HERE + "/s8_trades_checks.md", "w").write("# S8's fades with the five entry checks at each buy\n\n10 recorded days, 10 lots, net after charges, day stop off. * = the strike window moved under the PCR step.\n\n" + "\n".join(md) + "\n")
def levels(name, key, cuts):
    print(f"\n### {name}")
    for lab_, fn in cuts:
        out = []
        for who, rows in (("S8", s8), ("V2", v2)):
            v = [t.net_pnl for _, t, f in rows if key(f, t) is not None and fn(key(f, t))]
            out.append(f"{who}: {len(v):2d} trades, {sum(x > 0 for x in v):2d} won ({(sum(x > 0 for x in v) / len(v) if v else 0):4.0%}), net {sum(v):+9,.0f}, avg {(sum(v) / len(v) if v else 0):+7,.0f}")
        print(f"   {lab_:26s} " + " | ".join(out))
levels("Support strength (needs 0.55)", lambda f, t: f["wis"], [("0.55 to 0.65", lambda x: x < .65), ("0.65 to 0.80", lambda x: .65 <= x < .80), ("0.80 or more", lambda x: x >= .80)])
levels("Support is holding (last 4 updates)", lambda f, t: (f["ups"], f["downs"]), [("flat: 0 up, 0 down", lambda x: x == (0, 0)), ("tie with movement (1/1, 2/2)", lambda x: x[0] == x[1] and x[0] > 0), ("1 more up than down", lambda x: x[0] - x[1] == 1), ("2 or more ups ahead", lambda x: x[0] - x[1] >= 2)])
levels("Support's OI, last 2 minutes", lambda f, t: f["wall_d2_pct"], [("fell", lambda x: x < 0), ("unchanged", lambda x: x == 0), ("rose under 1%", lambda x: 0 < x < 1), ("rose 1% or more", lambda x: x >= 1)])
levels("Support's OI, last 10 minutes", lambda f, t: f["wall_d10_pct"], [("fell over 2%", lambda x: x < -2), ("fell up to 2%", lambda x: -2 <= x < 0), ("rose up to 2%", lambda x: 0 <= x < 2), ("rose over 2%", lambda x: x >= 2)])
levels("PCR step the entry relied on", lambda f, t: ("level" if f["pcr_by_level"] else f["pcr_step"]), [("passed by level, not by step", lambda x: x == "level"), ("under 0.002", lambda x: x != "level" and x < .002), ("0.002 to 0.005", lambda x: x != "level" and .002 <= x < .005), ("0.005 to 0.010", lambda x: x != "level" and .005 <= x < .010), ("0.010 or more", lambda x: x != "level" and x >= .010)])
levels("Distance from NIFTY to the support (30-80 allowed)", lambda f, t: f["dist"], [("30 to 45", lambda x: x < 45), ("45 to 60", lambda x: 45 <= x < 60), ("60 to 80", lambda x: x >= 60)])
levels("S8's market type", lambda f, t: t.signal_type, [("quiet", lambda x: "QUIET" in x), ("moving", lambda x: "FADE" in x or "S1V2" in x)])
levels("Option bought", lambda f, t: t.option_type.value, [("CE (at put support)", lambda x: x == "CE"), ("PE (at call resistance)", lambda x: x == "PE")])
B = {"growing": lambda f: f["ups"] > f["downs"], "strong 0.65+": lambda f: f["wis"] >= .65, "2 min up": lambda f: f["wall_d2"] > 0, "10 min up": lambda f: (f["wall_d10_pct"] or -1) >= 0,
     "PCR step 0.005+": lambda f: f["pcr_by_level"] or f["pcr_step"] >= .005, "near (under 50)": lambda f: f["dist"] < 50}
def combo(rows, names, want):
    v = [t.net_pnl for _, t, f in rows if all(B[n](f) == w for n, w in zip(names, want))]
    return len(v), sum(x > 0 for x in v), sum(v)
print("\n### combinations of two checks (yes/no each): S8, with V2 beside it")
res = []
for a, c in itertools.combinations(B, 2):
    for want in itertools.product([True, False], repeat=2):
        n, w, s = combo(s8, (a, c), want); n2, w2, s2 = combo(v2, (a, c), want)
        res.append((s / n if n else 0, f"{a}: {'yes' if want[0] else 'no '} + {c}: {'yes' if want[1] else 'no '}", n, w, s, n2, w2, s2))
res.sort(reverse=True)
for avg, lab_, n, w, s, n2, w2, s2 in [r for r in res if r[2] >= 5]:
    print(f"   {lab_:48s} S8 {n:2d} trades {w:2d} won {s:+9,.0f} avg {avg:+7,.0f} | V2 {n2:2d} trades {w2:2d} won {s2:+9,.0f} avg {(s2 / n2 if n2 else 0):+7,.0f}  {'SAME SIGN' if s * s2 > 0 else 'differs'}")
print("\n### the same for one check alone")
for a in B:
    for want in (True, False):
        n, w, s = combo(s8, (a,), (want,)); n2, w2, s2 = combo(v2, (a,), (want,))
        print(f"   {a:18s} {'yes' if want else 'no ':3s} S8 {n:2d} trades {w:2d} won {s:+9,.0f} avg {(s/n if n else 0):+7,.0f} | V2 {n2:2d} trades {w2:2d} won {s2:+9,.0f} avg {(s2/n2 if n2 else 0):+7,.0f}")
print("\n### how many of the six are 'yes' at entry")
for who, rows in (("S8", s8), ("V2", v2)):
    for k in range(7):
        v = [t.net_pnl for _, t, f in rows if sum(bool(fn(f)) for fn in B.values()) == k]
        if v: print(f"   {who} {k} of 6: {len(v):2d} trades, {sum(x > 0 for x in v):2d} won, net {sum(v):+9,.0f}, avg {sum(v)/len(v):+7,.0f}")
print("\n### winners against losers, S8: the middle value of each check")
import statistics as st
for lab_, key in (("strength", lambda f: f["wis"]), ("ups minus downs", lambda f: f["ups"] - f["downs"]), ("2 min %", lambda f: f["wall_d2_pct"]), ("10 min %", lambda f: f["wall_d10_pct"]), ("PCR step", lambda f: f["pcr_step"]), ("distance", lambda f: f["dist"])):
    w = [key(f) for _, t, f in s8 if t.net_pnl > 0 and key(f) is not None]; l = [key(f) for _, t, f in s8 if t.net_pnl <= 0 and key(f) is not None]
    print(f"   {lab_:16s} winners ({len(w)}) median {st.median(w):+8.3f} | losers ({len(l)}) median {st.median(l):+8.3f}")
