"""
Signal audit: what every entry condition of the wall fade said when a trade was bought, by how much it passed,
and what the rest of the market said at that moment. 14 Dec trade by trade, then all fades of the 10 recorded days.
"""
import sys, statistics as st; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
from app.modules.strategies import indicators as ind
V2, S8 = "S1_FADE_V2", "S8_ADAPTIVE"
def feats(d, t):
    sn = [s for s in lib.market(d)[0] if s.ts <= t.entry_time]; cur = sn[-1]; ce = t.option_type.value == "CE"; sg = 1 if ce else -1
    side = "pe_oi" if ce else "ce_oi"; W = t.wall_strike
    ser = [getattr(s.points[W], side) for s in sn[-21:] if W in s.points]
    l5 = ser[-5:]; oim = sum((y > x) - (y < x) for x, y in zip(l5, l5[1:])); ups = sum(y > x for x, y in zip(l5, l5[1:])); dns = sum(y < x for x, y in zip(l5, l5[1:]))
    f = dict(oim=oim, ups=ups, downs=dns, wall_d2=l5[-1] - l5[0], wall_d2_pct=(l5[-1] / l5[0] - 1) * 100, wall_d10_pct=(ser[-1] / ser[0] - 1) * 100 if len(ser) > 20 else None)
    p0, p2 = sn[-3].pcr, cur.pcr
    f["pcr_step"] = (p2 - p0) * sg; f["pcr"] = p2; f["pcr_window_moved"] = set(sn[-3].points) != set(cur.points)
    f["pcr_by_level"] = (p2 > 1.0) if ce else (p2 < 0.90)
    mx = max((p.pe_oi if ce else p.ce_oi) for p in cur.points.values()); pt = cur.points[W]
    f["wis"] = ind.wall_strength(pt.pe_oi if ce else pt.ce_oi, pt.pe_chg if ce else pt.ce_chg, mx); f["dist"] = abs(cur.spot - W)
    # the other side: writing against the trade at the strike just beyond spot (calls above for a CE trade)
    opp = [k for k in cur.points if (k >= cur.spot if ce else k <= cur.spot)]; K = min(opp, key=lambda k: abs(k - cur.spot)) if opp else None
    old = sn[-21] if len(sn) > 20 else None
    if K and old and K in old.points:
        a = getattr(old.points[K], "ce_oi" if ce else "pe_oi"); b_ = getattr(cur.points[K], "ce_oi" if ce else "pe_oi"); f["opp_build10_pct"] = (b_ / a - 1) * 100 if a else None; f["opp_strike"] = K
    else: f["opp_build10_pct"] = None
    old15 = sn[-31] if len(sn) > 30 else None
    if old15:
        c0 = p0_ = dc = dp = 0
        for k, p in cur.points.items():
            q = old15.points.get(k)
            if q is None or abs(k - cur.spot) > 200: continue
            c0 += q.ce_oi; p0_ += q.pe_oi; dc += p.ce_oi - q.ce_oi; dp += p.pe_oi - q.pe_oi
        f["flow15"] = (dp - dc) / (c0 + p0_) * 100 * sg if c0 and p0_ else None
    else: f["flow15"] = None
    spots = [s.spot for s in sn]; f["from_open"] = (cur.spot - spots[0]) * sg; f["vs_mean"] = (cur.spot - sum(spots) / len(spots)) * sg
    f["move30"] = (cur.spot - sn[-61].spot) * sg if len(sn) > 60 else None; f["move5"] = (cur.spot - sn[-11].spot) * sg if len(sn) > 10 else None
    f["full_day"] = sn[0].ts[11:16] <= "09:30"
    return f
def show(d, t, f):
    print(f"\n{d[5:]} {t.entry_time[11:16]} bought {t.strike:.0f} {t.option_type.value} leaning on the {'put floor' if t.option_type.value == 'CE' else 'call wall'} at {t.wall_strike:.0f}  →  {t.exit_reason} {t.net_pnl:+,.0f}")
    print(f"   REQUIRED and passed:")
    print(f"     wall is big enough      strength {f['wis']:.2f} (needs 0.55), {f['dist']:.0f} points from NIFTY (needs 30-80)")
    print(f"     wall is holding         last 4 steps: {f['ups']} up, {f['downs']} down, score {f['oim']:+d} (needs 0 or more). Net change in 2 min: {f['wall_d2']:+,} ({f['wall_d2_pct']:+.1f}%), in 10 min: {f['wall_d10_pct']:+.1f}%")
    print(f"     PCR moving our way      {f['pcr_step']:+.3f} in one minute (needs anything above 0){' — the strike window moved, so this is not a real change' if f['pcr_window_moved'] else ''}")
    print(f"   NOT LOOKED AT by the fade (+ is for the trade, − is against):")
    print(f"     other side being written at {f.get('opp_strike', 0):.0f}: {f['opp_build10_pct']:+.1f}% in 10 min" if f["opp_build10_pct"] is not None else "     other side: n/a")
    print(f"     writers' net flow, 15 min: {f['flow15']:+.1f}%   NIFTY vs today's open: {f['from_open']:+.0f}   vs the day's average: {f['vs_mean']:+.0f}   last 30 min: {f['move30']:+.0f}   last 5 min: {f['move5']:+.0f}")
print("=" * 30, "14 Dec, S8's three trades (as replayed; the same entries as live)")
s8d = b.s8_days(0)
for t in s8d["2026-12-14"][:3]: show("2026-12-14", t, feats("2026-12-14", t))
print("\n" + "=" * 30, "PCR and the strike window, 14 Dec")
sn = lib.market("2026-12-14")[0]; by = {}
for s in sn: by.setdefault((min(s.points), max(s.points)), []).append(s.pcr)
for k, v in sorted(by.items()): print(f"   strikes {k[0]:.0f}-{k[1]:.0f}: {len(v):3d} snapshots, PCR {min(v):.3f} to {max(v):.3f}, median {st.median(v):.3f}")
jumps = [(a.ts[11:19], round(a.pcr, 3), round(c.pcr, 3)) for a, c in zip(sn, sn[1:]) if set(a.points) != set(c.points)]
print(f"   the window moved {len(jumps)} times that day; PCR before → after:", jumps[:8])
steps = [abs(c.pcr - a.pcr) for a, c in zip(sn, sn[2:]) if set(a.points) == set(c.points)]
print(f"   normal one-minute PCR change with the same window: median {st.median(steps):.4f}, 90% under {sorted(steps)[int(len(steps)*.9)]:.4f}")
print("\n" + "=" * 30, "all fades on the 10 days: does the measure at entry separate winners from losers?")
def study(name, per):
    rows = [(t, feats(d, t)) for d in D for t in per[d] if "MOMO" not in t.signal_type]
    print(f"\n## {name}: {len(rows)} fades, net {sum(t.net_pnl for t, _ in rows):+,.0f}")
    def split(label, key, groups):
        out = []
        for gl, fn in groups:
            v = [t.net_pnl for t, f in rows if key(f) is not None and fn(key(f))]
            out.append(f"{gl}: {len(v):2d} trades, {sum(x > 0 for x in v):2d} won, {sum(v):+9,.0f}")
        print(f"   {label:38s} " + " | ".join(out))
    split("wall holding score", lambda f: f["oim"], [("0 (ups = downs)", lambda x: x == 0), ("+1 or more", lambda x: x >= 1)])
    split("wall net change, 2 min", lambda f: f["wall_d2"], [("fell", lambda x: x < 0), ("rose", lambda x: x >= 0)])
    split("wall change, 10 min", lambda f: f["wall_d10_pct"], [("fell", lambda x: x < 0), ("rose", lambda x: x >= 0)])
    split("PCR step size", lambda f: None if f["pcr_by_level"] else f["pcr_step"], [("tiny, under 0.005", lambda x: x < .005), ("0.005 or more", lambda x: x >= .005)])
    split("PCR step with a moved window", lambda f: f["pcr_window_moved"], [("moved", lambda x: x), ("same window", lambda x: not x)])
    split("other side written, 10 min", lambda f: f["opp_build10_pct"], [("grew 5%+ (against)", lambda x: x >= 5), ("under 5%", lambda x: x < 5)])
    split("writers' flow, 15 min", lambda f: f["flow15"], [("against (-1% or worse)", lambda x: x <= -1), ("neutral/for", lambda x: x > -1)])
    split("NIFTY vs today's open (full days)", lambda f: f["from_open"] if f["full_day"] else None, [("40+ against", lambda x: x <= -40), ("otherwise", lambda x: x > -40)])
    split("NIFTY vs the day's average", lambda f: f["vs_mean"] if f["full_day"] else None, [("20+ against", lambda x: x <= -20), ("otherwise", lambda x: x > -20)])
    split("last 5 minutes", lambda f: f["move5"], [("10+ against", lambda x: x <= -10), ("otherwise", lambda x: x > -10)])
    def score(f): return sum([f["oim"] == 0, f["wall_d2"] < 0, (f["opp_build10_pct"] or 0) >= 5, (f["flow15"] or 0) <= -1, f["full_day"] and f["from_open"] <= -40])
    for n in range(0, 6):
        v = [t.net_pnl for t, f in rows if score(f) == n]
        if v: print(f"   warnings at entry = {n}: {len(v):2d} trades, {sum(x > 0 for x in v):2d} won, {sum(v):+9,.0f}, avg {sum(v)/len(v):+7,.0f}")
    return rows
r8 = study("S8 (day stop off)", s8d); r2 = study("V2 (day stop off)", lib.all_days(V2, day_stop=0))
print("\n14 Dec S8 trades, warnings:", [(t.entry_time[11:16], sum([f['oim'] == 0, f['wall_d2'] < 0, (f['opp_build10_pct'] or 0) >= 5, (f['flow15'] or 0) <= -1, f['full_day'] and f['from_open'] <= -40]), round(t.net_pnl)) for t, f in r8 if t.entry_time[:10] == "2026-12-14"])
