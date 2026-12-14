"""
Shared replay harness.
V3 + S8: every way of combining them, on the 10 recorded days (engine replay, ticks, primed context,
day stop 1,000 per lot). Writes trades.md (day by day, trade by trade) next to this file.
"""
import sys, contextlib, statistics as st; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/new_strategies_2026-12-15")
from base import *
from datetime import datetime
from app.modules.strategies import s8_adaptive as s8
from app.modules.strategies.models import OptionType
SE = lib.engine_mod.StrategyEngine
V3, S8 = "S1_FADE_V3", "S8_ADAPTIVE"; PAIR = (V3, S8); HERE = __file__.rsplit("/", 1)[0]
ORIG = dict(can=SE._can_enter, stop=SE.day_stop_hit, enter=SE._enter_trade, dv3=SE._detect_s1v3, ds8=SE._detect_s8, decide=s8.decide)
def dt(x): return datetime.fromisoformat(x)

@contextlib.contextmanager
def patched(shared_slot=False, shared_pause=0, joint_stop=False, s8_first=False, gate=None, s8_mode="all"):
    """gate: how S8's reading filters V3's entries (None, 'full', 'sides', 'quiet', 'quiet_dead'). s8_mode: 'all', 'momentum', 'no_quiet', 'off'."""
    async def can(self, sid, params, now):
        if sid in PAIR and shared_slot:
            other = S8 if sid == V3 else V3
            if self._open_for(other): return False
            if shared_pause:
                ex = [t.exit_signal_time or t.exit_time for t in self._closed_cache if t.strategy == other and t.exit_time]
                if ex and (now - max(dt(e) for e in ex)).total_seconds() < shared_pause * 60: return False
        return await ORIG["can"](self, sid, params, now)
    def stop(self, sid, today):
        if sid in PAIR and joint_stop:
            return self.day_pnl(V3, today) + self.day_pnl(S8, today) <= -cfg.day_stop_loss(V3)
        return ORIG["stop"](self, sid, today)
    async def enter(self, snap, sid, signal_type, wall, option_type, *a, **k):
        if sid == V3 and gate:
            now = a[5]; r = self.context.last
            if r is None or r.ts != snap.ts: return
            d = ORIG["decide"](r, snap.expiry == now.strftime("%Y-%m-%d"), now.hour * 60 + now.minute + now.second / 60)
            if gate == "full" and d.playbook not in (s8.FADE, s8.QUIET): return
            if gate == "quiet" and d.playbook != s8.QUIET: return
            if gate == "quiet_dead" and not (d.playbook == s8.QUIET or (d.playbook is None and "not moving" in d.reason)): return
            if gate == "moving" and d.playbook != s8.FADE: return
            if gate.endswith("_noexp") and snap.expiry == now.strftime("%Y-%m-%d"): return      # expiry day: no fades at all
            if not gate.startswith("against") and d.sides in ("CE", "PE") and d.sides != option_type.value: return
            if gate.startswith("side_only"): return await ORIG["enter"](self, snap, sid, signal_type, wall, option_type, *a, **k)
            lim = cfg.S8_AGAINST_UNITS * r.unit; mv = r.move30 if option_type == OptionType.CE else -r.move30
            if r.minutes_seen >= 30 and lim > 0 and mv <= -lim: return
        return await ORIG["enter"](self, snap, sid, signal_type, wall, option_type, *a, **k)
    def decide(reading, expiry_day, minute):
        d = ORIG["decide"](reading, expiry_day, minute)
        if s8_mode == "momentum" and d.playbook != s8.MOMENTUM: return s8.Decision(None, "NONE", "x")
        if s8_mode == "no_quiet" and d.playbook == s8.QUIET: return s8.Decision(None, "NONE", "x")
        if s8_mode == "off": return s8.Decision(None, "NONE", "x")
        return d
    async def dv3(self, *a): self._deferred_v3 = a
    async def ds8(self, *a):
        await ORIG["ds8"](self, *a)
        await ORIG["dv3"](self, *self._deferred_v3)
    SE._can_enter, SE.day_stop_hit, SE._enter_trade, s8.decide = can, stop, enter, decide
    if s8_first: SE._detect_s1v3, SE._detect_s8 = dv3, ds8
    try: yield
    finally: SE._can_enter, SE.day_stop_hit, SE._enter_trade, SE._detect_s1v3, SE._detect_s8, s8.decide = ORIG["can"], ORIG["stop"], ORIG["enter"], ORIG["dv3"], ORIG["ds8"], ORIG["decide"]

def run(**kw):
    with patched(**kw): return {d: lib.run(d, [V3, S8], day_stop=1000) for d in D}
def line(label, per, scale=1.0, lots="10"):
    """per: {day: [(net, trade)]}"""
    dn = [sum(n for n, _ in per[d]) * scale for d in D]; ns = [n * scale for d in D for n, _ in per[d]]
    w = sum(n > 0 for n in ns)
    print(f"{label:58s} {sum(dn):+9,.0f} n {len(ns):3d} win {w/max(len(ns),1):4.0%} worst day {min(dn):+8,.0f} worst trade {min(ns or [0]):+8,.0f} up/dn {sum(x>0 for x in dn)}/{sum(x<0 for x in dn)} lots {lots:5s}| " + " ".join(f"{x/1000:+5.1f}" for x in dn))
    return dn
def as_per(res, keep=lambda t: True): return {d: [(t.net_pnl, t) for t in res[d] if keep(t)] for d in D}

