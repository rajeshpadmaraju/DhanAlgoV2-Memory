import sys, io, contextlib, statistics, json, bisect, asyncio
from pathlib import Path
from datetime import datetime
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
with contextlib.redirect_stdout(io.StringIO()):
    import sim4
from sim4 import TICK, DAYS, ev, winner, net, fams, V3
W = [t for t in TICK if t["reason"] == "wall_collapse_exit" and t["exit"] >= t["entry"]]
print("How concentrated is the gain? (change vs selling at the signal, 19 winning trades, 10 lots)")
for label, kw in [("trail 3% max 3m", dict(mode="trail", g=.03, X=3)), ("trail 5% max 3m", dict(mode="trail", g=.05, X=3)),
                  ("limit +3% stop 3% max 3m", dict(mode="limit", r=.03, z=.03, X=3)), ("limit +2% stop 2% max 3m", dict(mode="limit", r=.02, z=.02, X=3)),
                  ("limit +1% stop 2% max 3m", dict(mode="limit", r=.01, z=.02, X=3)),
                  ("hold 3m floor 3%", dict(mode="floor", z=.03, X=3)), ("hold 3m floor 5%", dict(mode="floor", z=.05, X=3))]:
    ch = sorted(net(t, winner(t, **kw)[0]) - t["net"] for t in W)
    print(f"   {label:26s} total {sum(ch):+8,.0f} | better {sum(c>0 for c in ch)} worse {sum(c<0 for c in ch)} | biggest gain {ch[-1]:+,.0f}, biggest loss {ch[0]:+,.0f} | WITHOUT the best trade {sum(ch[:-1]):+8,.0f} | median trade {statistics.median(ch):+,.0f}")
allitems = [x for v in fams.values() for x in v]
no_out = [t for t in TICK if not (t["day"] == "2026-12-04" and t["entry_time"][11:16] == "13:33")]
d = [ev(trades=no_out, **k)[0] - ev(trades=no_out)[0] for l, k in allitems]
print(f"\nAll {len(d)} winner settings WITHOUT the 4 Dec 13:33 trade: {sum(x>0 for x in d)} beat V3, median {statistics.median(d):+,.0f}, best {max(d):+,.0f}, worst {min(d):+,.0f}")

# 9 Dec at live prices
import tick_replay as tr
from app.modules.strategies.charges import compute_charges
DAY = "2026-12-09"; live = json.load(open(Path(__file__).parent / "live-2026-12-09.json"))
P = live["positions"]; P = list(P.values()) if isinstance(P, dict) else P
pos = sorted([p for p in P if p["bought_qty"] > 0], key=lambda p: p["opened_at"])
v2 = [t for t in asyncio.run(tr.run(DAY, ["S1_FADE_V2"])) if t.strategy == "S1_FADE_V2"]
ticks = tr.load_ticks(DAY); R = 0.9985
def seg(sid, a, b):
    T, X = ticks[sid]; i, j = bisect.bisect_left(T, a), bisect.bisect_right(T, b); return list(zip(T[i:j], X[i:j]))
print("\n9 Dec LIVE winners (algo-sold, 1300 qty): what each rule would have got")
for label, mode, k in [("limit +3% stop 3% max 3m", "limit", dict(r=.03, z=.03, X=3)), ("limit +2% stop 2% max 3m", "limit", dict(r=.02, z=.02, X=3)),
                       ("trail 3% max 3m", "trail", dict(g=.03, X=3)), ("hold 3m floor 3%", "floor", dict(z=.03, X=3))]:
    tot = 0; parts = []
    for p, t in zip(pos, v2):
        q = p["bought_qty"]; buy = p["bought_value"] / q; sell = p["sold_value"] / p["sold_qty"]
        if p["exit_reason"] == "sold_outside" or sell < buy: continue
        ts0 = datetime.fromisoformat(t.exit_time).timestamp(); path = seg(p["security_id"], ts0, ts0 + k["X"] * 60 + 5)
        sig = path[0][1]; peak = sig; out = None
        for ts, px in path[1:]:
            peak = max(peak, px); el = ts - ts0
            if mode == "limit":
                lim = int(sig * (1 + k["r"]) * 20) / 20
                if px >= lim + 0.05: out = (lim, "limit"); break
                if px <= sig * (1 - k["z"]): out = (px * R, "stop"); break
            elif mode == "trail" and px <= peak * (1 - k["g"]): out = (px * R, "trail"); break
            elif mode == "floor" and px <= sig * (1 - k["z"]): out = (px * R, "floor"); break
            if el >= k["X"] * 60: out = (px * R, "time"); break
        new = out[0]; tot += (new - sell) * q
        parts.append(f'{p["opened_at"][11:16]} {sell:.2f}->{new:.2f} {out[1]} ({(new-sell)*q:+,.0f})')
    print(f"   {label:26s} {tot:+8,.0f} | " + " | ".join(parts))
