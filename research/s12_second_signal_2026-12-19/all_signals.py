"""
S12 Snap Back as it is (every signal), November and December 2026, with fixed exits: +10% target (limit) or -5% stop,
whichever first, else 15:10. Variant "+ own exits": S12's own exit also sells if it comes first.
Same signals and price paths as run.py (S12's engine, day stop off; Nov + 1-15 Dec 1-minute history, 1-18 Dec recordings).
A signal that comes while our trade of the day is still open is skipped (one trade at a time). Day stop: no new trade
once the day is down Rs 1,000 per lot (10,000 at 10 lots). 10 lots, after charges.
Run: cd ~/Developer/DhanAlgoBackendV2 && S12_TARGET=0.10 S12_STOP=0.05 .venv/bin/python <this file>
"""
import os, importlib.util
_spec = importlib.util.spec_from_file_location("second_signal_run", os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)   # not "import run": the recorded-days script has that name

DAY_STOP = 1000 * R.QTY / 65

def simulate(days, own_exit):
    rows = []
    for day, (T, path_of) in days.items():
        free, day_net = 0.0, 0.0
        for b in T:
            at = R.ep(b["e"])
            if at < free:
                rows.append(dict(day=day, e=b["e"][11:19], skip="our trade still open")); continue
            if day_net <= -DAY_STOP:
                rows.append(dict(day=day, e=b["e"][11:19], skip="day stop")); continue
            path = path_of(b)
            if own_exit:                                   # S12's own exit ends the path: sell there at its price
                end = R.ep(b["x"]); path = [p for p in path if p[0] <= end]
            xt, xp, why = R.exit_on(path, at, b["ep"], day)
            if own_exit and (xt is None or why == "no price after"):
                xt, xp, why = R.ep(b["x"]), b["xp"], f"S12's own ({b['why']})"
            r = R.result(b, xt, xp, why); r["s12_net"] = round(b["net"])
            if why.startswith("S12's own") and "gross" in b:   # its own exit: its own result (it may have sold half earlier)
                r["net"], r["gross"] = round(b["net"]), round(b["gross"])
            rows.append(r); day_net += r["net"]; free = xt or at
    return rows

def show(name, rows):
    T = [r for r in rows if "net" in r]
    print(f"\n===== {name} =====")
    for r in rows:
        if "skip" in r: print(f"{r['day']} {r['e']}  skipped: {r['skip']}"); continue
        print(f"{r['day']} {r['e']} {r['k']:.0f} {r['ot']} buy {r['buy']:7.2f} -> {r['x']} {r['sell']:7.2f} {r['why']:32s} net {r['net']:+8,} | S12's own exit {r['s12_net']:+8,}")
    w = sum(r["net"] > 0 for r in T); n = sum(r["net"] for r in T)
    print(f"TOTAL {len(T)} trades, {w} won, {len(T)-w} lost, net {n:+,} (gross {sum(r['gross'] for r in T):+,}); "
          f"targets {sum(r['why'].startswith('target') for r in T)}, stops {sum(r['why'].startswith('stop') for r in T)}, "
          f"15:10 {sum(r['why'].startswith('15:10') for r in T)}, S12's own {sum(r['why'].startswith('S12') for r in T)} | "
          f"S12 as it is on the same signals: {sum(r['s12_net'] for r in T):+,}")
    return n

if __name__ == "__main__":
    hd, rd = R.history_days(), R.recorded_days()
    nov = {d: (v[0], (lambda b, v=v: v[1].get((b["ot"], b["k"]), []))) for d, v in hd.items() if d < "2026-12-01"}
    dec = {d: (v, (lambda b, d=d: R.tick_path(d, b["sid"]))) for d, v in rd.items()}
    for own in (False, True):
        tag = f"+{R.TARGET:.0%} / -{R.STOP:.0%} / 15:10" + (" + S12's own exits" if own else "")
        a = show(f"November, {tag}", simulate(nov, own)); b = show(f"December 1-18, {tag}", simulate(dec, own))
        print(f"\n### {tag}: November {a:+,} + December {b:+,} = {a + b:+,}")
