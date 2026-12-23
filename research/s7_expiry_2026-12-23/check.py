"""Is the 1-minute test fair to S7? The recorded expiry days (1, 8, 15 Dec) replayed on our own 30-second snapshots, also with the
30-second check moved by a few seconds, against the 1-minute test; and the 2026 total without any spread, slippage or charges."""
import os; os.environ["TZ"] = "Asia/Kolkata"
import sys, io, json, contextlib, importlib.util
H = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("rec", os.path.join(H, "..", "s12_recorded_days_2026-12-17", "run.py")); rec = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(rec)
T = json.load(open(H + "/trades_2026.json")); S7 = "S7_EXPIRY_SCALP"
def go(x, dl=None):
    rec.P.days = rec.SRV if x >= "2026-12-15" else rec.OWN
    rec.lib._md[x] = rec.full[x] if dl is None else (rec.shift(x, dl),) + tuple(rec.full[x][1:])
    with contextlib.redirect_stdout(io.StringIO()): return [t for t in rec.lib.run(x, [S7], day_stop=1000) if t.strategy == S7]
for x in ("2026-12-01", "2026-12-08", "2026-12-15"):
    a = go(x); print(x, "recorded from", rec.full[x][0][0].ts[11:19], "| recorded", f"{sum(t.net_pnl for t in a):+,.0f}", [(t.entry_time[11:16], round(t.net_pnl)) for t in a],
        "| 1-minute test", f"{sum(t['net'] for t in T[x]):+,.0f}", [(t['e'][:5], round(t['net'])) for t in T[x]])
    if rec.lib.load_ticks(x):
        z = {dl: go(x, dl) for dl in (5, 10, 15, 20, 25)}
        print("     30-second check moved by:", {dl: (len(v), round(sum(t.net_pnl for t in v))) for dl, v in z.items()}, "average", round(sum(sum(t.net_pnl for t in v) for v in z.values()) / 5))
al = [t for v in T.values() for t in v]; Q = 650
clean = sum((t["xp"] / (1 - .0062) - t["ep"] / (1 + .0056)) * Q for t in al)     # undo half spread and 0.5% slippage
print(f"\n2026: net {sum(t['net'] for t in al):+,.0f} | before charges {sum(t['gross'] for t in al):+,.0f} | no spread, slippage or charges at all about {clean:+,.0f} | average invested {sum(t['ep'] * Q for t in al) / len(al):,.0f}")
