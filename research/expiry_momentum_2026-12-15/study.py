"""S8's expiry-morning momentum trades on the recorded expiry days: direction filter, bigger break, live buy limit, live prices. Research only."""
import sys, bisect; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
from datetime import datetime
from app.modules.strategies import s7_expiry_scalp as s7, s8_adaptive as s8
X = ["2026-12-01", "2026-12-08", "2026-12-15"]; N = "2026-12-15"
s_, v_ = load_recording(lib.REC / f"snapshots-{N}.jsonl"); lib._md[N] = (s_, candles_from_snapshots(s_), v_); lib.TICK_DAYS.append(N)
S8 = "S8_ADAPTIVE"; ORIG = s7.breakout; hm = lambda t: t.entry_time[11:19]
def run(direction=False, buf=0.0):
    def bo(engine, snap):
        f = ORIG(engine, snap)
        if f is None: return None
        r = engine.context.last
        if direction and ((f[0].value == "CE") != (snap.spot > r.session_mean)): return None
        return f
    s7.breakout = bo; keep = cfg.S7_BREAK_BUFFER_POINTS; cfg.S7_BREAK_BUFFER_POINTS = buf
    try: return {d: [t for t in lib.run(d, [S8], day_stop=1000) if t.strategy == S8] for d in X}
    finally: s7.breakout = ORIG; cfg.S7_BREAK_BUFFER_POINTS = keep
def row(l, p):
    ts = [t for d in X for t in p[d]]; print(f"{l:34s} {sum(t.net_pnl for t in ts):+8,.0f} n {len(ts):2d} won {sum(t.net_pnl>0 for t in ts):2d} | " + " ".join(f"{d[8:]}: {sum(t.net_pnl for t in p[d]):+7,.0f} ({len(p[d])})" for d in X))
print("buffer now", cfg.S7_BREAK_BUFFER_POINTS, "| 5 lots, net"); base = run(buf=cfg.S7_BREAK_BUFFER_POINTS); row("as built", base)
for l, a in [("1 direction filter", (True, 0)), ("2 break 5+", (False, 5)), ("2 break 10+", (False, 10)), ("1+2 direction, 5+", (True, 5)), ("1+2 direction, 10+", (True, 10))]: row(l, run(*a))
print("\nas-built trades")
for d in X:
    for t in base[d]:
        sn = [s for s in lib.market(d)[0] if s.ts <= t.entry_time]; m = sum(s.spot for s in sn) / len(sn); print(d[5:], hm(t), f"{t.strike:.0f}{t.option_type.value}", t.entry_price, "->", t.exit_price, t.exit_reason, f"{t.net_pnl:+,.0f}", f"spot-avg {sn[-1].spot-m:+.0f}", t.notes[1][16:75])
print("\n3 live buy limit (order reaches Dhan 1.4s after the snapshot, waits 5s; fill = first trade at or under the limit)")
T = {d: lib.load_ticks(d) for d in X[1:]}
def win(d, sid, a, b):
    ts, px = T[d].get(str(sid), ([], [])); i, j = bisect.bisect_left(ts, a), bisect.bisect_right(ts, b); return list(zip(ts[i:j], px[i:j]))
tot = {}
for d in X[1:]:
    for t in base[d]:
        s = next(s for s in lib.market(d)[0] if s.ts == t.entry_time); p = s.points[t.strike]; ask = p.ce_ask if t.option_type.value == "CE" else p.pe_ask
        t0 = datetime.fromisoformat(s.ts).timestamp(); w = win(d, t.security_id, t0 + 1.4, t0 + 6.9); o = []
        for b_ in (.01, .02, .03, .05, .10):
            f = next((x for _, x in w if x <= ask * (1 + b_)), None); pnl = None if f is None else (t.exit_price - f) * t.quantity - 80
            z = tot.setdefault(b_, [0, 0, 0.0]); z[0] += 1
            if f is not None: z[1] += 1; z[2] += pnl
            o.append(f"{b_:.0%}:" + (f"{f:.2f}" if f else "MISS"))
        print(d[5:], hm(t), f"{t.strike:.0f}{t.option_type.value}", "ask", ask, "ticks", len(w), [x for _, x in w][:8], " ".join(o), f"paper {t.net_pnl:+,.0f}")
for b_, z in tot.items(): print(f"   limit {b_:.0%}: filled {z[1]} of {z[0]}, net {z[2]:+,.0f}")
print("\n4 live prices (own simulation, 5 lots, entry at trade price + half spread, sale at trade price - half spread, 80 charges)")
def sim(d, te, tx):
    sn = lib.market(d)[0]; st = [datetime.fromisoformat(s.ts).timestamp() for s in sn]; nt, np_ = T[d].get("13", ([], []))
    ev = [(x, 0, i) for i, x in enumerate(st)]
    if te: ev += [(x, 1, i) for i, x in enumerate(nt)]
    ev.sort(); pos = None; last = -1e9; out = []
    def opt(sid, t): ts, px = T[d].get(str(sid), ([], [])); i = bisect.bisect_right(ts, t) - 1; return px[i] if i >= 0 and t - ts[i] < 15 else None
    def mod(t): return ((t + 19800) % 86400) / 60
    k = -1
    for t, kind, i in ev:
        if kind == 0: k = i
        if k < 0 or pos and t < pos["busy"]: continue
        if pos or t - last < 600 or not 585 <= mod(t) <= 750 or sum(o[3] for o in out) <= -10000: 
            if not pos: continue
        if pos is None:
            if te != bool(kind): continue
            spot = sn[i].spot if kind == 0 else np_[i]; w = [sn[j].spot for j in range(k + (kind == 1)) if 0 < t - st[j] <= 1800]
            if len(w) < 60 * cfg.S7_MIN_WINDOW_COVERAGE: continue
            ot = "ce" if spot > max(w) else "pe" if spot < min(w) else None
            if not ot: continue
            K = min(sn[k].points, key=lambda q: abs(q - spot)); p = sn[k].points[K]; sid = getattr(p, ot + "_sid"); h = max((getattr(p, ot + "_ask") - getattr(p, ot + "_bid")) / 2, .05)
            x = opt(sid, t + 1.5)
            if not x or x < cfg.S7_MIN_PREMIUM: continue
            e = x + h; pos = dict(e=e, h=h, sid=sid, t=t, K=K, ot=ot, busy=t)
            ts, px = T[d][str(sid)]; a = bisect.bisect_right(ts, t + 1.5); trail = None; done = None
            pts = list(zip(ts[a:], px[a:])) if tx else [(q, opt(sid, q)) for q in st if q > t]
            for q, x in pts:
                if x is None: continue
                b_ = x - h
                if b_ >= e * (1 + cfg.S7_TRAIL_ARM_PCT): trail = max(trail or 0, b_ * (1 - cfg.S7_TRAIL_PCT))
                why = "trail" if trail and b_ <= trail else "stop" if not trail and b_ <= e * .8 else "time" if q - t >= 600 else None
                if why: done = (q, b_, why); break
            if not done: pos = None; continue
            out.append((datetime.fromtimestamp(t).strftime("%H:%M:%S"), f"{K:.0f}{ot.upper()}", f"{e:.2f}->{done[1]:.2f} {done[2]}", (done[1] - e) * 325 - 80)); last = done[0]; pos = None
    return out
for l, a in [("30s entry, 30s exit", (0, 0)), ("live entry", (1, 0)), ("live exit", (0, 1)), ("live entry + exit", (1, 1))]:
    r = {d: sim(d, *map(bool, a)) for d in X[1:]}; print(f"{l:22s} total {sum(o[3] for d in r for o in r[d]):+8,.0f} | " + " | ".join(f"{d[8:]}: {sum(o[3] for o in r[d]):+,.0f} ({len(r[d])})" for d in r))
    for d in r: print("     ", d[8:], "; ".join(f"{o[0]} {o[1]} {o[2]} {o[3]:+,.0f}" for o in r[d]))
