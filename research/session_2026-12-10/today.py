import json, pickle, sys, bisect
from datetime import datetime, timezone, timedelta
from pathlib import Path
H = Path(__file__).parent
IST = timezone(timedelta(hours=5, minutes=30))
DAY = sys.argv[1] if len(sys.argv) > 1 else "2026-12-10"
T = [t for t in pickle.load(open(H / "paths.pkl", "rb")) if t["day"] == DAY]
live = json.load(open(H / f"live-{DAY}.json")); P = live["positions"]; P = list(P.values()) if isinstance(P, dict) else P
pos = sorted([p for p in P if p["bought_qty"] > 0], key=lambda p: p["opened_at"])
snaps = [json.loads(l) for l in open(f"data/recordings/snapshots-{DAY}.jsonl")]
st = [datetime.fromisoformat(s["ts"]).timestamp() for s in snaps]; sp = [s["spot"] for s in snaps]
def spot_at(ts): return sp[min(bisect.bisect_left(st, ts), len(sp) - 1)]
def hm(ts): return datetime.fromtimestamp(ts, IST).strftime("%H:%M:%S")
print("NIFTY through the day:", " ".join(f'{snaps[i]["ts"][11:16]}={snaps[i]["spot"]:.0f}' for i in range(0, len(snaps), 30)))
hi = max(range(len(sp)), key=lambda i: sp[i]); lo = min(range(len(sp)), key=lambda i: sp[i])
print(f'open {sp[0]:.0f}, high {sp[hi]:.0f} at {snaps[hi]["ts"][11:16]}, low {sp[lo]:.0f} at {snaps[lo]["ts"][11:16]}, close {sp[-1]:.0f}\n')
for p, t in zip(pos, T):
    q = p["bought_qty"]; buy = p["bought_value"] / q; sell = p["sold_value"] / p["sold_qty"]
    t0 = datetime.fromisoformat(t["entry_time"]).timestamp(); t1 = t0 + t["hold"]
    lt1 = datetime.fromisoformat(p["closed_at"]).timestamp()
    path = t["path"]; inn = [(dt, px) for dt, px in path if dt <= t["hold"]]
    mx = max(inn, key=lambda x: x[1]); mn = min(inn, key=lambda x: x[1])
    after = [(dt, px) for dt, px in path if t["hold"] < dt <= t["hold"] + 900]
    amx = max(after, key=lambda x: x[1]); amn = min(after, key=lambda x: x[1])
    s0 = t["entry_spot"]; s_b15 = spot_at(t0 - 900); s_b30 = spot_at(t0 - 1800); s1 = spot_at(t1)
    ins = [sp[i] for i in range(len(st)) if t0 <= st[i] <= t1]
    side = "fade CE wall -> bought PE (bet: market falls)" if t["opt"] == "PE" else "fade PE floor -> bought CE (bet: market rises)"
    need = "down" if t["opt"] == "PE" else "up"
    print(f'--- {t["entry_time"][11:19]} {int(t["strike"])} {t["opt"]}  wall/floor {int(t["wall"])}  {side}')
    print(f'    NIFTY {s0:.0f} at entry ({s0-t["wall"]:+.0f} pts from the wall); 30 min before {s_b30:.0f} ({s0-s_b30:+.0f}), 15 min before {s_b15:.0f} ({s0-s_b15:+.0f}); during the trade {min(ins):.0f}-{max(ins):.0f}, at exit {s1:.0f} ({s1-s0:+.0f}; needed {need})')
    print(f'    LIVE: bought {buy:.2f}, sold {sell:.2f} at {p["closed_at"][11:19]} ({p["exit_reason"]}) = {(sell-buy)*q:+,.0f} | paper signal exit {hm(t1)} after {t["hold"]/60:.1f} min')
    print(f'    option in the trade: best {mx[1]:.2f} ({mx[1]/buy-1:+.1%}, {(mx[1]-buy)*q:+,.0f}) at +{mx[0]/60:.1f}m; worst {mn[1]:.2f} ({mn[1]/buy-1:+.1%}) at +{mn[0]/60:.1f}m')
    print(f'    15 min after the signal exit: best {amx[1]:.2f} ({(amx[1]-sell)*q:+,.0f} vs sale), worst {amn[1]:.2f} ({(amn[1]-sell)*q:+,.0f} vs sale)')
