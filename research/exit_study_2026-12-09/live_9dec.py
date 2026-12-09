"""9 Dec at LIVE prices (1300 qty): actual vs V2-algo-alone vs V3-algo-alone, on the recorded ticks."""
import asyncio, json, sys, bisect, statistics
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
import tick_replay as tr
from app.modules.strategies import config as cfg
from app.modules.strategies.charges import compute_charges
DAY = "2026-12-09"
live = json.load(open(Path(__file__).parent / "live-2026-12-09.json"))
pos = sorted([p for p in live["positions"].values() if p["bought_qty"] > 0] if isinstance(live["positions"], dict)
             else [p for p in live["positions"] if p["bought_qty"] > 0], key=lambda p: p["opened_at"])
v2 = [t for t in asyncio.run(tr.run(DAY, ["S1_FADE_V2"])) if t.strategy == "S1_FADE_V2"]
assert len(pos) == len(v2) == 8
ticks = tr.load_ticks(DAY)
def ltp_at(sid, ts):
    T, P = ticks[sid]; i = bisect.bisect_left(T, ts); return P[min(i, len(P) - 1)]
def path(sid, a, b):
    T, P = ticks[sid]; i, j = bisect.bisect_left(T, a), bisect.bisect_right(T, b); return list(zip(T[i:j], P[i:j]))
def net(buy, sell, q):
    return (sell - buy) * q - compute_charges(buy * q, sell * q, 2)["total"]
def tick_down(x): return int(x * 20 + 1e-9) / 20
# how the algo's real market sells compared with the LTP at the signal
ratios = []
rows = []
for p, t in zip(pos, v2):
    sid = p["security_id"]; q = p["bought_qty"]; buy = p["bought_value"] / q; sell = p["sold_value"] / p["sold_qty"]
    sig_ts = datetime.fromisoformat(t.exit_time).timestamp(); sig = ltp_at(sid, sig_ts)
    hand = p["exit_reason"] == "sold_outside"
    if not hand: ratios.append(sell / sig)
    rows.append(dict(p=p, t=t, sid=sid, q=q, buy=buy, sell=sell, sig_ts=sig_ts, sig=sig, hand=hand))
R = statistics.mean(ratios)
print(f"Algo's real sells vs LTP at the signal: {[round(r,4) for r in ratios]} mean {R:.4f}")
tot = {"actual": 0, "v2": 0, "v3": 0}; g = {"actual": 0, "v2": 0, "v3": 0}
print(f"\n{'entry':8s} {'option':10s} {'buy':>7s} | {'ACTUAL':>24s} | {'V2 ALGO ALONE':>24s} | {'V3 ALGO ALONE':>40s}")
for r in rows:
    buy, q, sid, sig, sig_ts = r["buy"], r["q"], r["sid"], r["sig"], r["sig_ts"]
    actual = r["sell"]
    v2_sell = actual if not r["hand"] else round(sig * R, 2)          # what the algo would have got at its own signal
    # V3 at live prices
    mkt_now = v2_sell
    why = "as V2"; v3_sell = v2_sell
    if mkt_now < buy and sig >= buy * (1 - cfg.S1V3_BOUNCE_MAX_DOWN):
        limit = tick_down(buy * (1 + cfg.S1V3_BOUNCE_LIMIT_PCT)); stop = sig * (1 - cfg.S1V3_BOUNCE_STOP_PCT)
        why = "timeout"; last = sig
        for ts, px in path(sid, sig_ts, sig_ts + cfg.S1V3_BOUNCE_WAIT_SEC):
            last = px
            if px >= limit + cfg.S1V3_BOUNCE_THROUGH: why = f"bounce +{ts - sig_ts:.0f}s"; v3_sell = limit; break
            if px <= stop: why = f"stop +{ts - sig_ts:.0f}s"; v3_sell = round(px * R, 2); break
        else:
            v3_sell = round(last * R, 2)
    for k, s in (("actual", actual), ("v2", v2_sell), ("v3", v3_sell)):
        tot[k] += net(buy, s, q); g[k] += (s - buy) * q
    print(f"{r['p']['opened_at'][11:19]} {r['p']['label'][6:14]:10s} {buy:7.2f} | {actual:7.2f} {('(you)' if r['hand'] else '(algo)'):6s} {net(buy,actual,q):+9,.0f} | {v2_sell:7.2f} {('(est.)' if r['hand'] else ''):6s} {net(buy,v2_sell,q):+9,.0f} | {v3_sell:7.2f} {why:14s} {net(buy,v3_sell,q):+9,.0f}  (signal LTP {sig:.2f}, {sig/buy-1:+.1%})")
print(f"\nGROSS  actual {g['actual']:+,.0f} | V2 algo alone {g['v2']:+,.0f} | V3 algo alone {g['v3']:+,.0f}")
print(f"NET    actual {tot['actual']:+,.0f} | V2 algo alone {tot['v2']:+,.0f} | V3 algo alone {tot['v3']:+,.0f}  | V3 - V2 {tot['v3']-tot['v2']:+,.0f}")
