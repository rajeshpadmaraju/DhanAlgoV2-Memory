"""
S12 Snap Back, November and December 2026, the user's rule (19 Dec 2026):
  ignore the day's first S12 signal; if the second signal is on the SAME side (CE/CE or PE/PE), buy it;
  sell at +8% (a limit order waiting at the exchange) or at -10% (stop), whichever comes first; else at 15:10.
S12's signals: its own engine with the day stop off (the first trade is not taken, so its loss must not block the second).
  November and 1-15 Dec: the 1-minute option history (research/history/hist.py). Price path: 1-minute bars of that strike;
     a bar that touches both levels counts as the STOP (we cannot see which came first).
  1-18 Dec: our own recordings (30 s snapshots + every tick). Price path: the recorded ticks (from 6 Dec; before that,
     the option chain's LTP every 30 s).
Buy price = S12's paper buy (mid + slippage). Stop sells at the tick / bar low that crossed it, 0.5% worse, never better than
the stop; a bar that opens below the stop sells at its open, 0.5% worse. Target fills at +8% exactly. 10 lots (650), charges.
Run: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import os; os.environ["TZ"] = "Asia/Kolkata"
import sys, io, csv, gzip, json, contextlib, pickle, datetime as dt
from pathlib import Path
H = Path(__file__).resolve().parent
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"
sys.path[:0] = [str(H.parent / "history"), str(H.parent / "new_strategies_2026-12-15"), str(H.parent / "s12_recorded_days_2026-12-17"), B]
from app.modules.strategies.charges import compute_charges
S, QTY, SLIP, SQ = os.environ.get("STRAT", "S12_SNAP_BACK"), 650, 0.005, "15:10"
TARGET, STOP = (float(os.environ.get("S12_TARGET", "0.08")), float(os.environ.get("S12_STOP", "0.10")))
ep = lambda iso: dt.datetime.fromisoformat(iso).timestamp()

def pick(trades):
    """(first, second) when the day has two signals on the same side, else None."""
    if len(trades) < 2: return None
    a, b = trades[0], trades[1]
    return (a, b) if a["ot"] == b["ot"] else None

def exit_on(path, entry_at, buy, day):
    """path: [(time, open, high, low)] after the entry. Returns (time, price, why)."""
    tgt, stp, sq = round(buy * (1 + TARGET), 2), round(buy * (1 - STOP), 2), ep(f"{day}T{SQ}:00+05:30")
    last = buy
    for t, o, h, l in path:
        if t <= entry_at: continue
        if t >= sq: return t, round(o * (1 - SLIP), 2), "15:10 sell"
        if o <= stp: return t, round(o * (1 - SLIP), 2), f"stop -{STOP:.0%} (gap)"
        hit_stop, hit_tgt = l <= stp, h >= tgt
        if hit_stop and hit_tgt and os.environ.get("BOTH") == "target":   # a bar that touched both: optimistic reading
            return t, tgt, f"target +{TARGET:.0%} (bar touched both)"
        if hit_stop: return t, round(min(stp, l if h == l else stp) * (1 - SLIP), 2), f"stop -{STOP:.0%}" + (" (bar touched both)" if hit_tgt else "")
        if hit_tgt: return t, tgt, f"target +{TARGET:.0%}"
        last = l if h == l else o
    return None, round(last * (1 - SLIP), 2), "no price after"

def result(b, xt, xp, why):
    q = b.get("q", QTY)                                # the strategy's own quantity (half-size trades exist)
    gross = (xp - b["ep"]) * q
    ch = compute_charges(b["ep"] * q, xp * q, 2)["total"]
    return dict(day=b["e"][:10], first=None, e=b["e"][11:19], ot=b["ot"], k=b["k"], buy=b["ep"], x=(dt.datetime.fromtimestamp(xt).strftime("%H:%M:%S") if xt else "-"),
                sell=xp, why=why, gross=round(gross), net=round(gross - ch))

# ── November and 1-15 Dec: the 1-minute history ──────────────────────────────
def history_days(first="2026-11-01", last="2026-12-15"):
    with contextlib.redirect_stdout(io.StringIO()):
        import hist
        from app.modules.strategies import config as cfg
        cfg.DAY_STOP_LOSS_PER_LOT = 0.0
        hist.context_days()
    out = {}
    for day in [d for d in hist.DAYS if first <= d <= last]:
        with contextlib.redirect_stdout(io.StringIO()):
            tr = [t for t in hist.run(day, [S]) if t.strategy == S]
        T = [dict(e=t.entry_time, x=t.exit_time, ot=t.option_type.value, k=t.strike, ep=t.entry_price, xp=t.exit_price, why=t.exit_reason, net=t.net_pnl, q=t.quantity, gross=t.gross_pnl) for t in tr]
        bars = {}
        with gzip.open(f"{hist.HIST}/{day}.csv.gz", "rt") as fh:
            for r in csv.DictReader(fh):
                bars.setdefault((r["type"], float(r["strike"])), []).append((int(r["ts"]) + 60, float(r["open"]), float(r["high"]), float(r["low"])))  # a bar is known at its end
        out[day] = (T, bars)
    return out

# ── 1-18 Dec: our recordings ─────────────────────────────────────────────────
def recorded_days():
    with contextlib.redirect_stdout(io.StringIO()):
        import run as rec
    out = {}
    for day in rec.DAYS:
        P = rec.P; P.days = rec.SRV if day >= "2026-12-15" else rec.OWN
        rec.lib._md[day] = rec.full[day]
        with contextlib.redirect_stdout(io.StringIO()):
            tr = [t for t in rec.lib.run(day, [S], day_stop=0) if t.strategy == S]
        out[day] = [dict(e=t.entry_time, x=t.exit_time, ot=t.option_type.value, k=t.strike, ep=t.entry_price, xp=t.exit_price, why=t.exit_reason, net=t.net_pnl, sid=str(t.security_id)) for t in tr]
    srv = json.load(open(H / "s12_trades_2026-12-18.json"))   # 18 Dec: the server's own paper trades
    out["2026-12-18"] = sorted([dict(e=t["entry_time"], x=t["exit_time"], ot=t["option_type"], k=t["strike"], ep=t["entry_price"], xp=t["exit_price"], why=t["exit_reason"], net=t["net_pnl"], sid=t["security_id"]) for t in srv if t["strategy"] == S], key=lambda t: t["e"])
    return out

def tick_path(day, sid):
    """Every recorded tick of the contract; before 6 Dec there are no tick files: the 30 s option chain's LTP instead."""
    p = []
    folders = [Path(f"{B}/data/server/{x}") for x in ("recordings", "research_recordings")]   # both folders hold some days
    f = next((d / f"ticks-{day}.csv.gz" for d in folders if (d / f"ticks-{day}.csv.gz").exists()), None)
    if f is None:
        for line in open(next(d / f"snapshots-{day}.jsonl" for d in folders if (d / f"snapshots-{day}.jsonl").exists())):
            snap = json.loads(line); at = dt.datetime.fromisoformat(snap["ts"]).timestamp()
            for q in snap["points"]:
                for side in ("ce", "pe"):
                    if str(q.get(side + "_sid")) == sid and q.get(side + "_ltp", 0) > 0:
                        v = q[side + "_ltp"]; p.append((at, v, v, v))
        return p
    with gzip.open(f, "rt") as fh:
        next(fh)
        for line in fh:
            x = line.split(",", 3)
            if x[1] == sid:
                v = float(x[2]); p.append((int(x[0]) / 1000, v, v, v))
    return p

def table(name, days):
    rows, base = [], []
    for day, (T, path_of) in days.items():
        base += T
        two = pick(T)
        if two is None:
            rows.append(dict(day=day, note=f"{len(T)} signal(s)" + (f", sides {T[0]['ot']}/{T[1]['ot']}" if len(T) > 1 else "") + ": no trade")); continue
        a, b = two
        xt, xp, why = exit_on(path_of(b), ep(b["e"]), b["ep"], day)
        r = result(b, xt, xp, why); r["first"] = f"{a['e'][11:16]} {a['ot']} ({a['net']:+,.0f})"; r["s12_net"] = round(b["net"]); rows.append(r)
    print(f"\n===== {name} =====")
    for r in rows:
        if "note" in r: print(f"{r['day']}  {r['note']}"); continue
        print(f"{r['day']}  first {r['first']:22s} | second {r['e']} {r['k']:.0f} {r['ot']} buy {r['buy']:7.2f} -> {r['x']} {r['sell']:7.2f} {r['why']:16s} net {r['net']:+8,} | S12's own exit of it {r['s12_net']:+8,}")
    T = [r for r in rows if "net" in r]
    w = sum(r["net"] > 0 for r in T)
    print(f"RULE: {len(T)} trades, {w} won, {len(T)-w} lost, net {sum(r['net'] for r in T):+,} (gross {sum(r['gross'] for r in T):+,}); "
          f"targets {sum(r['why'].startswith('target') for r in T)}, stops {sum(r['why'].startswith('stop') for r in T)}, 15:10 {sum(r['why'].startswith('15:10') for r in T)}")
    print(f"S12 as it is, every signal, same days: {len(base)} trades, net {sum(t['net'] for t in base):+,.0f}")
    return rows

if __name__ == "__main__":
    hd = history_days()
    rd = recorded_days()
    nov = {d: (v[0], (lambda b, v=v: v[1].get((b["ot"], b["k"]), []))) for d, v in hd.items() if d < "2026-12-01"}
    dec_h = {d: (v[0], (lambda b, v=v: v[1].get((b["ot"], b["k"]), []))) for d, v in hd.items() if d >= "2026-12-01"}
    dec_r = {d: (v, (lambda b, d=d: tick_path(d, b["sid"]))) for d, v in rd.items()}
    out = {"November (1-minute history)": table("November 2026 (1-minute history)", nov),
           "December 1-18 (our recordings, every tick)": table("December 1-18 (our recordings, every tick)", dec_r),
           "December 1-15 (1-minute history, for comparison)": table("December 1-15 (1-minute history, for comparison)", dec_h)}
    json.dump(out, open(H / f"results-t{TARGET:g}-s{STOP:g}.json", "w"), indent=1, default=str)
