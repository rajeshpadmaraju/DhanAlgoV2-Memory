"""
S12 Snap Back, every signal of a year (YEAR=2025 default), with a 4% stop and S12's own exits (whichever first): month-by-month report.
Signals: S12's own engine on the 1-minute option history (research/history/hist.py), day stop off in the engine.
Price path for the stop: 1-minute bars of the traded strike (a bar is known at its end; a bar that opens under the stop
sells at its open). Stop fills 0.5% worse. One trade at a time; day stop Rs 1,000 per lot (no new trade once the day is
down 10,000). 10 lots (650), after charges. Same simulation as all_signals.py.
Run: cd ~/Developer/DhanAlgoBackendV2 && S12_TARGET=99 S12_STOP=0.04 .venv/bin/python <this file>
"""
import os, json, importlib.util, collections
H = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(H, f"{name}.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
R = load("run"); A = load("all_signals")
A.R = R

if __name__ == "__main__":
    YEAR = os.environ.get("YEAR", "2025")
    hd = R.history_days(f"{YEAR}-01-01", f"{YEAR}-12-31")
    days = {d: (v[0], (lambda b, v=v: v[1].get((b["ot"], b["k"]), []))) for d, v in hd.items()}
    OWN = os.environ.get("OWN", "1") == "1"
    rows = A.simulate(days, own_exit=OWN)
    base = {d: v[0] for d, v in hd.items()}
    T = [r for r in rows if "net" in r]
    stop = f"{R.STOP:.0%}"
    print(f"{R.S} {YEAR} ({min(hd)} to {max(hd)}), every signal, -{stop} stop + {'own exits' if OWN else f'+{R.TARGET:.0%} target, else 15:10'}, 10 lots, after charges. {len(hd)} trading days.\n")
    head = f"{'Month':8s} {'Trades':>6s} {'Won':>4s} {'Net':>10s} | {'As it is':>12s} | {'Best trade':>34s} | {'Worst trade':>34s} | {'Best day':>17s} | {'Worst day':>17s}"
    print(head); print("-" * len(head))
    months = collections.defaultdict(list)
    for r in T: months[r["day"][:7]].append(r)
    tot = dict(n=0, w=0, net=0, s12=0)
    for m in sorted({d[:7] for d in hd}):
        X = months.get(m, []); s12 = sum(t["net"] for d, v in base.items() if d[:7] == m for t in v)
        tot["n"] += len(X); tot["w"] += sum(r["net"] > 0 for r in X); tot["net"] += sum(r["net"] for r in X); tot["s12"] += s12
        if not X:
            print(f"{m:8s} {0:6d} {0:4d} {0:+10,} | {s12:+12,.0f} | {'-':>34s} | {'-':>34s} | {'-':>17s} | {'-':>17s}"); continue
        best, worst = max(X, key=lambda r: r["net"]), min(X, key=lambda r: r["net"])
        byday = collections.Counter()
        for r in X: byday[r["day"]] += r["net"]
        bd, wd = max(byday, key=byday.get), min(byday, key=byday.get)
        f = lambda r: f"{r['day'][8:]} {r['k']:.0f}{r['ot']} {r['net']:+8,} {r['why'][:10]}"
        print(f"{m:8s} {len(X):6d} {sum(r['net'] > 0 for r in X):4d} {sum(r['net'] for r in X):+10,} | {s12:+12,.0f} | {f(best):>34s} | {f(worst):>34s} | "
              f"{bd[8:]}: {byday[bd]:+9,} | {wd[8:]}: {byday[wd]:+9,}")
    print("-" * len(head))
    print(f"{YEAR:8s} {tot['n']:6d} {tot['w']:4d} {tot['net']:+10,} | {tot['s12']:+12,.0f}")
    stops = [r for r in T if r["why"].startswith("stop")]; own = [r for r in T if not r["why"].startswith("stop")]
    print(f"\nExits: {len(stops)} at the stop (net {sum(r['net'] for r in stops):+,}), {len(own)} by S12's own exit (net {sum(r['net'] for r in own):+,}).")
    print(f"Skipped signals: {sum('skip' in r for r in rows)} ({collections.Counter(r['skip'] for r in rows if 'skip' in r)})")
    pos = sum(1 for m in months if sum(r['net'] for r in months[m]) > 0)
    print(f"Months in profit: {pos} of {len(months)}")
    eq = peak = dd = 0
    for r in sorted(T, key=lambda r: (r["day"], r["e"])):
        eq += r["net"]; peak = max(peak, eq); dd = min(dd, eq - peak)
    print(f"Largest fall from a high (drawdown): {dd:+,}")
    json.dump(rows, open(os.path.join(H, f"results-{R.S}-{YEAR}-stop{R.STOP:g}-" + ("own-exits" if OWN else f"target{R.TARGET:g}") + ".json"), "w"), indent=1, default=str)
