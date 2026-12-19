"""Does the OI writing balance since 09:15, read at 09:45 or 10:15, tell where NIFTY is at 12:00 or 15:15?
Strongest fifths by that year's values. Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>"""
import importlib.util, sys, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sp = importlib.util.spec_from_file_location("oistudy", os.path.join(os.path.dirname(os.path.abspath(__file__)), "study.py"))
S = importlib.util.module_from_spec(sp); sys.modules["oistudy"] = S; sp.loader.exec_module(S)

def day(d):
    spot, oi, px = S.read(f"{S.HIST}/{d}.csv.gz"); out = []
    if 0 not in spot: return d, out
    for t in (30, 60):
        for end in (165, 360):
            if t in spot and end in spot:
                atm = round(spot[t] / 50) * 50; pe, ce, base, n = S.near_change(oi, atm, 0, t)
                if n >= 16 and base > 0: out.append((t, end, (pe - ce) / base, spot[end] - spot[t]))
    return d, out

if __name__ == "__main__":
    files = sorted(p.name[:10] for p in Path(S.HIST).glob("202[56]-*.csv.gz"))
    with ProcessPoolExecutor(8) as ex: res = dict(ex.map(day, files))
    lines = []
    for y in ("2026", "2025"):
        for t in (30, 60):
            for end in (165, 360):
                R = sorted((z, m) for d, v in res.items() if d.startswith(y) for (a, b, z, m) in v if a == t and b == end)
                q = len(R) // 5; lo, hi = R[:q], R[-q:]
                hit = (sum(m < 0 for z, m in lo) + sum(m > 0 for z, m in hi)) / (len(lo) + len(hi)) * 100
                lines.append(f"{y} read at {'09:45' if t == 30 else '10:15'} -> NIFTY at {'12:00' if end == 165 else '15:15'}: strongest fifths right {hit:.0f}% | "
                             f"most PE written: NIFTY {sum(m for z, m in hi) / len(hi):+.1f} pts | most CE written: {sum(m for z, m in lo) / len(lo):+.1f} pts | days {len(R)}")
    print("\n".join(lines)); Path(os.path.dirname(os.path.abspath(__file__)), "results_longer.txt").write_text("\n".join(lines))
