"""What did each recorded day look like? 15-minute table of the inputs a context model could use."""
import json, sys, bisect
from datetime import datetime
DAYS = ["2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10"]
for d in (sys.argv[1:] or DAYS):
    rows = [json.loads(l) for l in open(f"data/recordings/snapshots-{d}.jsonl")]
    ts = [datetime.fromisoformat(r["ts"]).timestamp() for r in rows]; sp = [r["spot"] for r in rows]
    print(f"\n=== {d} (expiry {rows[0]['expiry']}) open {sp[0]:.0f} high {max(sp):.0f} low {min(sp):.0f} close {sp[-1]:.0f}")
    print("time   spot  fromOpen rng30 eff30 mv30  pcr   dCE30k dPE30k flow30k  ceWall peFloor  vix  strdl  iv")
    nxt = None
    for i, r in enumerate(rows):
        hm = r["ts"][11:16]
        if nxt is not None and hm < nxt: continue
        m = int(hm[:2]) * 60 + int(hm[3:]); m = (m // 15 + 1) * 15; nxt = f"{m//60:02d}:{m%60:02d}"
        j = bisect.bisect_left(ts, ts[i] - 1800); w = sp[j:i+1]
        path = sum(abs(b - a) for a, b in zip(w, w[1:])) or 1e-9
        pts = {p["strike"]: p for p in r["points"]}; old = {p["strike"]: p for p in rows[j]["points"]}
        near = [k for k in pts if abs(k - r["spot"]) <= 200 and k in old]
        dce = sum(pts[k]["ce_oi"] - old[k]["ce_oi"] for k in near); dpe = sum(pts[k]["pe_oi"] - old[k]["pe_oi"] for k in near)
        cw = max((k for k in pts if k > r["spot"]), key=lambda k: pts[k]["ce_oi"]); pf = max((k for k in pts if k < r["spot"]), key=lambda k: pts[k]["pe_oi"])
        atm = min(pts, key=lambda k: abs(k - r["spot"])); a = pts[atm]
        print(f"{hm} {r['spot']:6.0f} {r['spot']-sp[0]:+7.0f} {max(w)-min(w):5.0f} {abs(w[-1]-w[0])/path:5.2f} {w[-1]-w[0]:+5.0f} {r['pcr']:5.2f} {dce/1000:+7.0f} {dpe/1000:+7.0f} {(dpe-dce)/1000:+7.0f}  {cw:6.0f} {pf:6.0f} {r.get('vix') or 0:5.2f} {a['ce_ltp']+a['pe_ltp']:6.1f} {(a['ce_iv']+a['pe_iv'])/2:5.1f}")
