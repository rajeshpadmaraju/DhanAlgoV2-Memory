"""
Small target / small stop grid on a whole year: every signal of a strategy, sold at +T% (limit) or -S% (stop),
whichever first, else 15:10. Same simulation as year2025.py / all_signals.py (one trade at a time, day stop
Rs 1,000 per lot, 10 lots, after charges, 1-minute bars; a bar that touches both levels counts as the stop,
and the "optimistic" columns count it as the target).
Run: cd ~/Developer/DhanAlgoBackendV2 && STRAT=S12_SNAP_BACK YEAR=2026 .venv/bin/python <this file>
"""
import os, json, importlib.util, collections
H = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(H, f"{name}.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
R = load("run"); A = load("all_signals"); A.R = R
LEVELS = [0.01, 0.015, 0.02, 0.03, 0.04, 0.05]

if __name__ == "__main__":
    YEAR = os.environ.get("YEAR", "2026")
    hd = R.history_days(f"{YEAR}-01-01", f"{YEAR}-12-31")
    days = {d: (v[0], (lambda b, v=v: v[1].get((b["ot"], b["k"]), []))) for d, v in hd.items()}
    out = {}
    for both in ("", "target"):
        os.environ["BOTH"] = both
        for t in LEVELS:
            for s in LEVELS:
                R.TARGET, R.STOP = t, s
                T = [r for r in A.simulate(days, own_exit=False) if "net" in r]
                m = collections.Counter()
                for r in T: m[r["day"][:7]] += r["net"]
                out[(both or "stop", t, s)] = (sum(r["net"] for r in T), len(T), sum(r["net"] > 0 for r in T), sum(v > 0 for v in m.values()), len(m))
    print(f"{R.S} {YEAR} ({min(hd)} to {max(hd)}), every signal, +target / -stop, else 15:10, 10 lots, after charges.")
    for both, name in (("stop", "a bar touching both levels = STOP (careful)"), ("target", "a bar touching both levels = TARGET (optimistic)")):
        print(f"\nNet for the year, {name}. Rows: target; columns: stop. [months in profit]")
        print("target \\ stop " + "".join(f"{s:>16.1%}" for s in LEVELS))
        for t in LEVELS:
            print(f"{t:>12.1%}  " + "".join(f"{out[(both, t, s)][0]:>+10,} [{out[(both, t, s)][3]:>2}]" for s in LEVELS))
    best = sorted(out.items(), key=lambda kv: -kv[1][0])[:5]
    print("\nBest five:", [(k[0], f"+{k[1]:.1%}/-{k[2]:.1%}", f"{v[0]:+,}", f"{v[1]} trades", f"{v[2]} won", f"{v[3]}/{v[4]} months") for k, v in best])
    pos = [(k, v) for k, v in out.items() if v[0] > 0]
    print(f"Positive cells: {len(pos)} of {len(out)}", [(k[0], f"+{k[1]:.1%}/-{k[2]:.1%}", f"{v[0]:+,}") for k, v in pos])
    json.dump({f"{k[0]}|{k[1]}|{k[2]}": v for k, v in out.items()}, open(os.path.join(H, f"grid-{R.S}-{YEAR}.json"), "w"), indent=1)
