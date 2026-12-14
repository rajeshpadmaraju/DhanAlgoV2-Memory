"""V3 + S8: every way of combining them (harness.py has the replay patches). Writes trades.md."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from harness import *
base = run()
v3 = as_per(base, lambda t: t.strategy == V3); s8p = as_per(base, lambda t: t.strategy == S8)
print("per day:", " ".join(d[8:] for d in D), "(01, 08 expiry)")
print("\n## A. Each alone, and both side by side without talking to each other")
line("V3 alone", v3); line("S8 alone", s8p)
line("both, 5 + 5 lots (half size each)", as_per(base), .5, "5+5"); line("both, 10 + 10 lots (double capital)", as_per(base), 1, "10+10")

print("\n## B. One position at a time between them (10 lots each trade)")
out = {}
for label, kw in [("shared slot, V3 gets first pick", dict(shared_slot=True)), ("shared slot, S8 gets first pick", dict(shared_slot=True, s8_first=True)),
                  ("shared slot + shared 15-min pause, V3 first", dict(shared_slot=True, shared_pause=15)), ("shared slot + shared 15-min pause, S8 first", dict(shared_slot=True, shared_pause=15, s8_first=True)),
                  ("shared slot + one day stop of 10,000, V3 first", dict(shared_slot=True, joint_stop=True)), ("shared slot + one day stop, S8 first", dict(shared_slot=True, joint_stop=True, s8_first=True)),
                  ("shared slot + pause + one day stop, V3 first", dict(shared_slot=True, shared_pause=15, joint_stop=True)), ("shared slot + pause + one day stop, S8 first", dict(shared_slot=True, shared_pause=15, joint_stop=True, s8_first=True))]:
    out[label] = run(**kw); line(label, as_per(out[label]))
    by = {s: sum(t.net_pnl for d in D for t in out[label][d] if t.strategy == s) for s in PAIR}; n = {s: sum(1 for d in D for t in out[label][d] if t.strategy == s) for s in PAIR}
    print(f"{'':58s}   of which V3 {by[V3]:+,.0f} ({n[V3]} trades), S8 {by[S8]:+,.0f} ({n[S8]} trades)")

print("\n## C. One strategy: S8's reading of the market picks the trades, V3's exits manage them (S8 keeps only its expiry-morning trades)")
for label, kw in [("S8 picks (dead/quiet/moving, side, against), V3 exits", dict(gate="full", s8_mode="momentum", joint_stop=True)),
                  ("...side + against rules only (trades in a dead market too)", dict(gate="sides", s8_mode="momentum", joint_stop=True)),
                  ("...only in a MOVING market", dict(gate="moving", s8_mode="momentum", joint_stop=True)),
                  ("...the same, no expiry-morning trades", dict(gate="full", s8_mode="off", joint_stop=True)),
                  ("...separate day stops (10k fades, 5k momentum)", dict(gate="full", s8_mode="momentum"))]:
    out[label] = run(**kw); line(label, as_per(out[label]))
print("\n## D. Split by market type: V3 trades the QUIET market, S8 the MOVING market and expiry mornings")
for label, kw in [("V3 in quiet, S8 otherwise; shared slot, one day stop", dict(gate="quiet", s8_mode="no_quiet", shared_slot=True, joint_stop=True)),
                  ("V3 in quiet + dead, S8 otherwise; shared slot, one stop", dict(gate="quiet_dead", s8_mode="no_quiet", shared_slot=True, joint_stop=True)),
                  ("V3 in quiet, S8 otherwise; both free, own day stops", dict(gate="quiet", s8_mode="no_quiet")),
                  ("V3 ungated, S8 without quiet; shared slot, one day stop", dict(s8_mode="no_quiet", shared_slot=True, joint_stop=True)),
                  ("V3 ungated, S8 without quiet; shared slot+pause, one stop", dict(s8_mode="no_quiet", shared_slot=True, shared_pause=15, joint_stop=True)),
                  ("V3 ungated + S8 expiry mornings only; one day stop", dict(s8_mode="momentum", shared_slot=True, joint_stop=True))]:
    out[label] = run(**kw); line(label, as_per(out[label]))

print("\n## E. Choose ONE of the two for the whole day")
dv = {d: sum(n for n, _ in v3[d]) for d in D}; ds = {d: sum(n for n, _ in s8p[d]) for d in D}
def pick(label, chooser):
    ch = {d: chooser(i, d) for i, d in enumerate(D)}; dn = [dv[d] if ch[d] == "V3" else ds[d] for d in D]
    print(f"{label:58s} {sum(dn):+9,.0f} worst day {min(dn):+8,.0f} up/dn {sum(x>0 for x in dn)}/{sum(x<0 for x in dn)} | " + " ".join(f"{ch[d]:>2s}{x/1000:+5.1f}" for d, x in zip(D, dn)))
pick("hindsight: the better one every day (cannot be traded)", lambda i, d: "V3" if dv[d] >= ds[d] else "S8")
pick("expiry day → S8, other days → V3", lambda i, d: "S8" if d in EXPIRY else "V3")
pick("yesterday's winner trades today (first day S8)", lambda i, d: "S8" if i == 0 else ("V3" if dv[D[i-1]] >= ds[D[i-1]] else "S8"))
pick("yesterday's loser trades today (first day S8)", lambda i, d: "S8" if i == 0 else ("S8" if dv[D[i-1]] >= ds[D[i-1]] else "V3"))
morn = {}
for d in D:
    sn = lib.market(d)[0]; xs = [x.spot for x in sn if x.ts[11:16] < "10:30"]; morn[d] = (max(xs) - min(xs)) if len(xs) > 100 else None
print("   morning range 09:15-10:30:", {d[8:]: (round(v) if v else None) for d, v in morn.items()}, "| V3 minus S8:", {d[8:]: round((dv[d]-ds[d])/1000, 1) for d in D})
for T in (100, 130, 160, 200):
    pick(f"morning range >= {T} → S8, else V3 (unknown → S8)", lambda i, d, T=T: "S8" if (morn[d] is None or morn[d] >= T or d in EXPIRY) else "V3")
    pick(f"morning range >= {T} → V3, else S8 (expiry/unknown → S8)", lambda i, d, T=T: "S8" if (morn[d] is None or d in EXPIRY or morn[d] < T) else "V3")

print("\n## F. Trades both took (same option within 3 minutes) and trades only one took")
def near(t, others): return [o for o in others if o.strike == t.strike and o.option_type == t.option_type and abs((dt(o.entry_time) - dt(t.entry_time)).total_seconds()) <= 180]
sh = [(a, near(a, [t for _, t in s8p[d]])[0]) for d in D for _, a in v3[d] if near(a, [t for _, t in s8p[d]])]
o3 = [a for d in D for _, a in v3[d] if not near(a, [t for _, t in s8p[d]])]; o8 = [a for d in D for _, a in s8p[d] if not near(a, [t for _, t in v3[d]])]
print(f"both: {len(sh)} trades, managed by V3 {sum(a.net_pnl for a, _ in sh):+,.0f} ({sum(a.net_pnl>0 for a,_ in sh)} won), by S8 {sum(b_.net_pnl for _, b_ in sh):+,.0f} ({sum(b_.net_pnl>0 for _,b_ in sh)} won)")
print(f"V3 only: {len(o3)} trades {sum(t.net_pnl for t in o3):+,.0f} ({sum(t.net_pnl>0 for t in o3)} won) | S8 only: {len(o8)} trades {sum(t.net_pnl for t in o8):+,.0f} ({sum(t.net_pnl>0 for t in o8)} won); of S8 only, expiry-morning {sum(t.net_pnl for t in o8 if 'MOMO' in t.signal_type):+,.0f} on {sum('MOMO' in t.signal_type for t in o8)}")
for play in ("QUIET", "FADE", "MOMO"):
    ts = [t for d in D for _, t in s8p[d] if play in t.signal_type]; print(f"   S8 {play}: {len(ts)} trades {sum(t.net_pnl for t in ts):+,.0f}")
# V3-only trades by what S8's reading said at that moment needs the context: replay once more and tag
tags = {}
async def tag_enter(self, snap, sid, signal_type, wall, option_type, *a, **k):
    if sid == V3:
        now = a[5]; r = self.context.last; d = ORIG["decide"](r, snap.expiry == now.strftime("%Y-%m-%d"), now.hour * 60 + now.minute) if r is not None and r.ts == snap.ts else None
        blk = s8.fade_block(r, d, option_type) if d is not None and d.playbook in (s8.FADE, s8.QUIET) else None
        tags[(snap.ts[:16], float(a[6] if False else k.get("trade_strike", wall)), option_type.value)] = (d.playbook if d and d.playbook else ("DEAD" if d and "not moving" in d.reason else "EXPIRY" if d and "xpiry" in d.reason else "NONE")) + (" blocked: " + blk.split(":")[0] if blk else "")
    return await ORIG["enter"](self, snap, sid, signal_type, wall, option_type, *a, **k)
SE._enter_trade = tag_enter
try: tagged = {d: lib.run(d, [V3], day_stop=1000) for d in D}
finally: SE._enter_trade = ORIG["enter"]
grp = {}
for d in D:
    for t in tagged[d]:
        g = tags.get((t.entry_time[:16], t.strike, t.option_type.value), "?"); grp.setdefault(g, []).append(t.net_pnl)
print("\n## G. V3's own trades by what S8's reading said when V3 bought")
for g, v in sorted(grp.items(), key=lambda x: -len(x[1])): print(f"   {g:42s} {len(v):3d} trades {sum(v):+9,.0f} won {sum(x>0 for x in v)} avg {sum(v)/len(v):+7,.0f}")

# ── trade by trade, day by day ──
best = "shared slot + shared 15-min pause, S8 first"
L = ["# V3 and S8, day by day and trade by trade", "", "Replay of the 10 recorded days, 10 lots, day stop ₹1,000 per lot, net after charges. 'Other one' says what the other strategy was doing when this trade was bought. "
     f"'One at a time' says what happens to this trade when the two share one position ({best}).", ""]
EXIT = {"wall_collapse_exit": "wall collapsed", "profit_target_exit": "+4.9% target", "hold_time_exceeded": "10-min cap", "sl_premium": "premium stop", "sl_spot": "spot stop", "t2_full": "T2 target",
        "trailing_stop_exit": "trailing stop", "time_exit": "time exit", "bounce_limit_exit": "sold on the bounce", "bounce_stop_exit": "no bounce: stop", "bounce_timeout_exit": "no bounce: 3 min up",
        "profit_limit_exit": "sold higher (limit)", "profit_stop_exit": "winner turned: stop", "profit_timeout_exit": "higher limit not reached"}
for d in D:
    a = [t for _, t in v3[d]]; b_ = [t for _, t in s8p[d]]; sl = out[best][d]
    L += [f"## {int(d[8:])} Dec" + (" (expiry)" if d in EXPIRY else ""), "", f"V3 {len(a)} trades {sum(t.net_pnl for t in a):+,.0f} · S8 {len(b_)} trades {sum(t.net_pnl for t in b_):+,.0f} · one at a time {len(sl)} trades {sum(t.net_pnl for t in sl):+,.0f}", "",
          "| Who | Bought | Option | Lots | Buy → sell | Sold | Why | Net | Other one | One at a time |", "|---|---|---|---|---|---|---|---|---|---|"]
    for t in sorted(a + b_, key=lambda t: (t.entry_time, t.strategy)):
        oth = b_ if t.strategy == V3 else a
        same = near(t, oth); hold = [o for o in oth if o.entry_time <= t.entry_time < o.exit_time and o not in same]
        rel = "same trade" if same else (f"holding {hold[0].strike:.0f} {hold[0].option_type.value}" if hold else "flat")
        took = any(x.strategy == t.strategy and x.entry_time == t.entry_time for x in sl)
        play = (" " + t.signal_type.split("_")[1].lower()) if t.strategy == S8 else ""
        L.append(f"| {'V3' if t.strategy == V3 else 'S8' + play} | {t.entry_time[11:16]} | {t.strike:.0f} {t.option_type.value} | {t.lots} | {t.entry_price:.2f} → {t.exit_price:.2f} | {t.exit_time[11:16]} | {EXIT.get(t.exit_reason, t.exit_reason)} | {t.net_pnl:+,.0f} | {rel} | {'taken' if took else 'skipped'} |")
    new = [x for x in sl if not any(x.strategy == t.strategy and x.entry_time == t.entry_time for t in a + b_)]
    for x in new: L.append(f"| {'V3' if x.strategy == V3 else 'S8'} (new) | {x.entry_time[11:16]} | {x.strike:.0f} {x.option_type.value} | {x.lots} | {x.entry_price:.2f} → {x.exit_price:.2f} | {x.exit_time[11:16]} | {EXIT.get(x.exit_reason, x.exit_reason)} | {x.net_pnl:+,.0f} | only when sharing | taken |")
    L.append("")
open(HERE + "/trades.md", "w").write("\n".join(L))
print("\nwrote trades.md")
