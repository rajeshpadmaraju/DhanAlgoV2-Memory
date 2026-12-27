"""
S12 Snap Back on every day we recorded ourselves (1-24 Dec 2026): real engine, 30 s snapshots + live ticks, 10 lots, day stop Rs 1,000 per
lot, after charges; checked against the server's own paper trades (reports, 15 Dec on) and against the 1-minute history test (s12_years.py).
Previous days for the yardstick: our recordings up to 14 Dec; from 15 Dec the server's own (as live), its missing last days from the recordings.
One process per day. Run after s12_years.py: cd ~/Developer/DhanAlgoBackendV2 && .venv/bin/python <this file>
"""
import os, sys, json, copy, asyncio, bisect, dataclasses as dc, datetime as dt
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "profit_target_2026-12-10"))
import lib
from lib import cfg, load_recording, InMemoryStrategyStore, ReplayEngine, IST
from app.modules.strategies.context import MarketContext
from app.modules.strategies.replay import candles_from_snapshots, to_chart_epoch
S = "S12_SNAP_BACK"; B = Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data"); cfg.DAY_STOP_LOSS_PER_LOT = 1000.0
DAYS = [f"2026-12-{n:02d}" for n in (1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24)]
def rec(day): lib.REC = B / ("recordings" if day <= "2026-12-04" else "server/recordings"); return lib.REC / f"snapshots-{day}.jsonl"
def ticks(day):
    rec(day); f = lib.REC / f"ticks-{day}.csv.gz"
    if day not in lib.TICK_DAYS and f.exists() and f.stat().st_size > 10_000: lib.TICK_DAYS.append(day)
    return lib.load_ticks(day)
def summary(day):
    c = MarketContext()
    for s in load_recording(rec(day))[0]: c.observe(s, None)
    return day, c.days[day]
def shift(snaps, tk, dl):
    """the 30 s check moved by `dl` seconds: prices from the ticks at the new moment"""
    def at(sid, t):
        a = tk.get(str(sid))
        if not a: return None
        i = bisect.bisect_right(a[0], t) - 1
        return a[1][i] if i >= 0 and t - a[0][i] <= 60 else None
    out = []
    for s in snaps:
        t = dt.datetime.fromisoformat(s.ts).timestamp() + dl; pts = {}
        for k, p in s.points.items():
            ch = {}
            if abs(k - s.spot) < 400:
                for sd in ("ce", "pe"):
                    old = getattr(p, sd + "_ltp"); new = at(getattr(p, sd + "_sid"), t)
                    if new and old:
                        ch[sd + "_ltp"] = new
                        for z in ("_bid", "_ask"):
                            v = getattr(p, sd + z)
                            if v: ch[sd + z] = round(max(.05, v + new - old), 2)
            pts[k] = dc.replace(p, **ch) if ch else p
        out.append(dc.replace(s, ts=dt.datetime.fromtimestamp(t, IST).isoformat(), epoch=to_chart_epoch(t), spot=at("13", t) or s.spot, points=pts))
    return out
async def _run(snaps, vix, tk, prev_days):
    store = InMemoryStrategyStore(); e = ReplayEngine(store, candles_from_snapshots(snaps), vix, [S]); e.context = MarketContext(); e.context.days = copy.deepcopy(prev_days); prev = None
    for s in snaps:
        cur = dt.datetime.fromisoformat(s.ts).timestamp()
        if tk and prev is not None and e.open_trades:
            feed = []
            for sid in {t.security_id for t in e.open_trades if t.security_id}:
                a = tk.get(sid, ([], [])); feed += [(a[0][i], sid, a[1][i]) for i in range(bisect.bisect_right(a[0], prev), bisect.bisect_right(a[0], cur))]
            for t, sid, p in sorted(feed):
                if any(x.security_id == sid for x in e.open_trades): await e.apply_tick_price(sid, p, dt.datetime.fromtimestamp(t, tz=IST))
        await e.process_snapshot(s, dt.datetime.fromisoformat(s.ts)); prev = cur
    return [dict(e=t.entry_time[11:19], x=t.exit_time[11:19], c=f"{t.strike:.0f}{t.option_type.value}", ep=t.entry_price, xp=t.exit_price, why=t.exit_reason, net=t.net_pnl) for t in sorted(store.closed, key=lambda t: t.entry_time)]
def one(a):
    day, prev = a; snaps, vix = load_recording(rec(day)); tk = ticks(day); out = {"rec": (snaps[0].ts[11:19], snaps[-1].ts[11:19], bool(tk))}
    out["base"] = asyncio.run(_run(snaps, vix, tk, prev))
    if tk:
        for dl in (5, 10, 15, 20, 25): out[dl] = asyncio.run(_run(shift(snaps, tk, dl), vix, tk, prev))
    return day, out
def paper(day):
    f = B / f"server/reports/report-{day}.md"; o = []
    if day < "2026-12-15" or not f.exists(): return None
    for l in f.read_text().splitlines():
        c = [q.strip() for q in l.split("|")]
        if len(c) > 12 and c[1] == S and ":" in c[2]: o.append((c[2], c[3].replace(" ", ""), float(c[6].replace(",", "")), float(c[8].replace(",", "")), float(c[12].replace(",", "").replace("+", ""))))
    return o
if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex:
        OWN = dict(ex.map(summary, DAYS)); cls = type(OWN[DAYS[0]]); fs = {f.name for f in dc.fields(cls)}
        SRV = {r["date"]: cls(**{k: v for k, v in r.items() if k in fs}) for r in json.load(open(H.parent / "s12_recorded_days_2026-12-17/server_days.json"))}
        LATE = {**SRV, **{k: v for k, v in OWN.items() if k > max(SRV)}}
        R = dict(ex.map(one, [(x, {k: v for k, v in (OWN if x < "2026-12-15" else LATE).items() if k < x}) for x in DAYS]))
    HIS = json.load(open(H / "trades_years.json")); n = lambda T: sum(t["net"] for t in T)
    for x in DAYS:
        T = R[x]["base"]; P = paper(x); a, b, tk = R[x]["rec"]
        print(f"{x} recorded {a}-{b} ticks {'yes' if tk else 'no '} | replay {len(T)} trades {n(T):+9,.0f} | server paper " + ("not running" if P is None else f"{len(P)} trades {sum(p[4] for p in P):+9,.0f}") + f" | 1-minute history {len(HIS[x])} trades {n(HIS[x]):+9,.0f}")
        for t in T: print(f"      {t['e']} {t['c']} {t['ep']:7.2f} -> {t['x']} {t['xp']:7.2f} {t['why']:20s} net {t['net']:+9,.0f}")
        for p in P or []: print(f"      paper {p[0]} {p[1]} {p[2]:.2f} -> {p[3]:.2f} net {p[4]:+,.0f}")
    A = [t for x in DAYS for t in R[x]["base"]]; w = [t["net"] for t in A if t["net"] > 0]; td = [n(R[x]["base"]) for x in DAYS if R[x]["base"]]
    print(f"TOTAL {len(A)} trades, {len(w)} won, net {n(A):+,.0f}; days with a trade {len(td)}, up {sum(v > 0 for v in td)}; three best trades {sum(sorted(w)[-3:]):+,.0f}")
    print("from 15 Dec (after the rules were fixed):", *(lambda T: (len(T), "trades", sum(t["net"] > 0 for t in T), "won", round(n(T))))([t for x in DAYS if x >= "2026-12-15" for t in R[x]["base"]]))
    for dl in ("base", 5, 10, 15, 20, 25): T = [t for x in DAYS for t in R[x].get(dl, [])]; print("30 s check moved by", dl, "s:", len(T), "trades", sum(t["net"] > 0 for t in T), "won", round(n(T)))
    full = [x for x in DAYS if x not in ("2026-12-01", "2026-12-02", "2026-12-22", "2026-12-23")]
    print("same", len(full), "fully recorded days: recording", round(sum(n(R[x]["base"]) for x in full)), "| 1-minute history", round(sum(n(HIS[x]) for x in full)), sum(len(HIS[x]) for x in full), "trades")
    json.dump(R, open(H / "trades_recorded.json", "w"), indent=1)
