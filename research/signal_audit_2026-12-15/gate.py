"""Would 'skip a fade with N or more warnings at entry' have helped, replayed properly (a skipped trade frees the slot for the next one)?"""
import sys, io, contextlib; sys.path.insert(0, __file__.rsplit("/", 1)[0])
with contextlib.redirect_stdout(io.StringIO()): import audit
from audit import *
from types import SimpleNamespace as NS
SE = lib.engine_mod.StrategyEngine; ORIG = SE._enter_trade
FLAGS = {"tie": lambda f: f["oim"] == 0, "wall_fell": lambda f: f["wall_d2"] < 0, "other_side": lambda f: (f["opp_build10_pct"] or 0) >= 5,
         "flow": lambda f: (f["flow15"] or 0) <= -1, "open": lambda f: f["full_day"] and f["from_open"] <= -40, "mean": lambda f: f["full_day"] and f["vs_mean"] <= -20,
         "pcr_tiny": lambda f: (not f["pcr_by_level"]) and f["pcr_step"] < .005}
def gated(ids, use, limit):
    async def enter(self, snap, sid, signal_type, wall, option_type, *a, **k):
        if sid in ids and "MOMO" not in signal_type:
            f = feats(snap.ts[:10], NS(entry_time=snap.ts, option_type=option_type, wall_strike=wall))
            if sum(bool(FLAGS[x](f)) for x in use) >= limit: return
        return await ORIG(self, snap, sid, signal_type, wall, option_type, *a, **k)
    return enter
def run(sid, use=None, limit=99):
    SE._enter_trade = gated((sid,), use, limit) if use else ORIG
    try: return b.s8_days(1000) if sid == S8 else lib.all_days(sid, day_stop=1000)
    finally: SE._enter_trade = ORIG
def row(label, pd):
    ts = [t for d in D for t in pd[d]]
    print(f"{label:60s} {lib.total(pd):+9,.0f} n {len(ts):3d} win {sum(t.net_pnl>0 for t in ts)/max(len(ts),1):4.0%} worst day {min(lib.net(v) for v in pd.values()):+8,.0f} up/dn {sum(lib.net(v)>0 for v in pd.values())}/{sum(lib.net(v)<0 for v in pd.values())} | " + " ".join(f"{lib.net(pd[d])/1000:+5.1f}" for d in D))
FIVE = ["tie", "wall_fell", "other_side", "flow", "open"]
for sid in (S8, "S15_HYBRID", V2, "S1_FADE_V3"):
    print(); row(f"{sid} as built", run(sid))
    for lim in (4, 3, 2): row(f"  skip with {lim}+ of the 5 warnings", run(sid, FIVE, lim))
    for one in ("tie", "pcr_tiny", "flow", "mean", "other_side"): row(f"  skip on one warning: {one}", run(sid, [one], 1))
    row("  skip on tie AND wall fell", run(sid, ["tie", "wall_fell"], 2)); row("  skip on tie AND tiny PCR step", run(sid, ["tie", "pcr_tiny"], 2))
