"""The built strategies (history_trades.pkl) against the search's own trades of the same five rules (strategy_finder)."""
import json, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "strategy_finder"))
os.environ["FINDER_2026"] = os.environ["R_UNLOCK_2026"] = "1"
import finder as F, simulate as S  # noqa: E402
from ideas import avwap as AV  # noqa: E402
from app.modules.strategies import config as cfg  # noqa: E402

H = pickle.load(open(f"{HERE}/history_trades.pkl", "rb"))
R = json.load(open(f"{F.HERE}/results-avwap.json"))
hm = lambda m: f"{(m + 555) // 60:02d}:{(m + 555) % 60:02d}"  # noqa: E731
for span in (F.FIND, F.CHECK):
    P = F.load(*span, AV); P.mid_key = AV.mid_key; P.skew_cut = R["skew_cut"]; F.price(P, S.SLIP)
    allow = F.allowed(AV, P)
    print(f"\n{span[0]} to {span[1]}")
    print(f"{'':22} {'search':>18} {'as built':>18} {'same entry':>10} {'search only':>11} {'built only':>10} {'net of the same trades: search / built':>40}")
    for sid, x in zip(cfg.AV_STRATEGY_IDS, R["finalists"]):
        s, d, t, side, net, ex = F.detail(AV, P, tuple(x["setting"]), tuple(x["partners"]), x["exit"], allow)
        a = {(P.days[i], hm(m + 1)): float(v) for i, m, v in zip(d, t, net)}
        b = {(q["day"], q["entry"][:5]): q["net"] for q in H["trades"] if q["s"] == sid and span[0] <= q["day"] <= span[1]}
        same = sorted(set(a) & set(b))
        print(f"{sid:22} {len(a):5} {sum(a.values()):12,.0f} {len(b):5} {sum(b.values()):12,.0f} {len(same):10} {len(set(a) - set(b)):11} {len(set(b) - set(a)):10} "
              f"{sum(a[k] for k in same):18,.0f} / {sum(b[k] for k in same):12,.0f}")
        if "-v" in sys.argv:
            print("   search only:", sorted(set(a) - set(b))[:12]); print("   built only: ", sorted(set(b) - set(a))[:12])
