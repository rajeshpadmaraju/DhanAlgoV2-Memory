"""
Day-wise trade list of every strategy: replay of the 8 recorded days with the current rules
(10 paper lots, day stop 1,000 per lot, S7 2,000; ticks where recorded; S8 context primed with earlier days).
Writes trades-by-day.md and trades-by-day.csv next to this file and prints S8's list.
"""
import sys, csv; sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/adaptive_2026-12-10"); sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/profit_target_2026-12-10")
from s8_backtest import *
HERE = Path(__file__).parent
IDS = list(cfg.STRATEGY_REGISTRY)
NAME = {"S1_FADE": "S1 Wall Fade v1 (frozen original)", "S1_FADE_V2": "V2 Wall Fade (the LIVE strategy; this is its paper copy)", "S1_FADE_V3": "V3 (V2 entries, new exits)",
        "S1_FADE_V4": "V4 (V2 + two entry rules)", "S1_FADE_V5": "V5 (V2 + 4.9% limit target)", "S2_BREAKOUT": "S2 Wall Breakout", "S3_PCR_SCALP": "S3 PCR Scalp",
        "S4_OI_BUILDUP": "S4 Buildup Scalp", "S6_IC_STRANGLE": "S6 Short Strangle / Iron Condor", "S7_EXPIRY_SCALP": "S7 Expiry Scalp", "S8_ADAPTIVE": "S8 Adaptive Picker"}
EXIT = {"wall_collapse_exit": "Wall collapsed", "profit_target_exit": "+4.9% target (limit)", "hold_time_exceeded": "Time cap", "sl_premium": "Premium stop", "sl_spot": "Spot stop",
        "t2_full": "T2 target", "t1_full": "T1 target", "trailing_stop_exit": "Trailing stop", "time_exit": "Time exit", "bounce_limit_exit": "Sold on the bounce (limit)",
        "bounce_stop_exit": "No bounce: stop", "bounce_timeout_exit": "No bounce: 3 min up", "profit_limit_exit": "Sold higher (limit)", "profit_stop_exit": "Winner turned: stop",
        "profit_timeout_exit": "Higher limit not reached", "pcr_reversal_exit": "PCR reversal", "buildup_reversal_exit": "Buildup reversal", "profit_target": "Profit target",
        "false_breakout_exit": "False breakout"}
PLAY = {"FADE": "Normal fade", "QUIET": "Quiet fade", "MOMO": "Expiry momentum"}
DAYNOTE = {"2026-12-01": "expiry day; recording only 10:41-12:17", "2026-12-02": "recording starts 10:51", "2026-12-08": "expiry day"}

res = {d: run(d, IDS, day_stop=1000) for d in DAYS}
rows = []
for d in DAYS:
    for sid in IDS:
        ts = [t for t in res[d] if t.strategy == sid]; cum = 0.0; stop = cfg.day_stop_loss(sid)
        for t in ts:
            cum += t.net_pnl
            if sid == "S6_IC_STRANGLE":
                option = f"sold {t.short_ce_strike:.0f} CE + {t.short_pe_strike:.0f} PE"; buy, sell = f"credit {t.entry_price:.2f}", f"bought back {t.exit_price:.2f}"
            else:
                option = f"{t.strike:.0f} {t.option_type.value}"; buy, sell = f"{t.entry_price:.2f}", f"{t.exit_price:.2f}"
            t1 = next((n for n in t.notes if n.startswith("T1 hit")), "")
            ctxnote = next((n for n in t.notes if n.startswith("Context:")), "")
            play = PLAY.get(t.signal_type.split("_")[1], "") if sid == "S8_ADAPTIVE" else ""
            regime = ctxnote[9:].split(" ")[0] if ctxnote else ("EXPIRY" if play == "Expiry momentum" else "")
            rows.append(dict(date=d, strategy=sid, entry=t.entry_time[11:19], option=option, lots=t.lots, quantity=t.quantity, buy=buy, exit=(t.exit_time or "")[11:19], sell=sell,
                             why=EXIT.get(t.exit_reason, t.exit_reason) + (" (half sold at T1 first)" if t1 else ""), gross=round(t.gross_pnl, 2), charges=round(t.charges, 2),
                             net=round(t.net_pnl, 2), day_so_far=round(cum, 2), day_stop=stop, stop_reached=bool(stop and cum <= -stop), playbook=play, market_at_entry=regime,
                             signal=t.signal_type))

with (HERE / "trades-by-day.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def money(x): return f"{x:+,.0f}"
out = ["# Day-wise trades of every strategy", "",
       "Replay of the 8 recorded days with the rules as they stand on 11 Dec 2026: 10 paper lots per trade (S8's expiry-morning trades 5), day stop ₹1,000 per lot "
       "(S7 expiry scalp ₹2,000), recorded ticks used on 3-10 Dec. Net = after charges. These are replays, not what ran live on those days: V3, V4, V5, S7 and S8 "
       "were built later and tuned on these same days. 🛑 = the strategy's day stop was reached by that trade (no new trade after it).", "",
       "## Net per day", "", "| Day | " + " | ".join(s.replace("S1_FADE_", "").replace("S1_FADE", "S1").split("_")[0] for s in IDS) + " |", "|---|" + "---|" * len(IDS)]
for d in DAYS:
    cells = []
    for sid in IDS:
        r = [x for x in rows if x["date"] == d and x["strategy"] == sid]
        cells.append((money(sum(x["net"] for x in r)) + (" 🛑" if any(x["stop_reached"] for x in r) else "")) if r else "–")
    out.append(f"| {d[8:]} Dec | " + " | ".join(cells) + " |")
out.append("| **Total** | " + " | ".join(f"**{money(sum(x['net'] for x in rows if x['strategy'] == sid))}**" if any(x["strategy"] == sid for x in rows) else "–" for sid in IDS) + " |")
out.append("| Trades | " + " | ".join(str(sum(1 for x in rows if x["strategy"] == sid)) for sid in IDS) + " |")
for d in DAYS:
    out += ["", f"## {int(d[8:])} Dec 2026" + (f" ({DAYNOTE[d]})" if d in DAYNOTE else ""), ""]
    for sid in IDS:
        r = [x for x in rows if x["date"] == d and x["strategy"] == sid]
        if not r:
            continue
        wins = sum(x["net"] > 0 for x in r)
        out += [f"### {NAME[sid]}: {len(r)} trade(s), {wins} won, net {money(sum(x['net'] for x in r))}", ""]
        extra = " Playbook | Market at entry |" if sid == "S8_ADAPTIVE" else ""
        out += ["| Entry | Option | Lots | Bought | Exit | Sold | Why it was sold | Net ₹ | Day so far |" + extra, "|---|---|---|---|---|---|---|---|---|" + ("---|---|" if extra else "")]
        for x in r:
            tail = f" {x['playbook']} | {x['market_at_entry']} |" if extra else ""
            out.append(f"| {x['entry']} | {x['option']} | {x['lots']} | {x['buy']} | {x['exit']} | {x['sell']} | {x['why']} | {money(x['net'])} | {money(x['day_so_far'])}{' 🛑' if x['stop_reached'] else ''} |" + tail)
        out.append("")
(HERE / "trades-by-day.md").write_text("\n".join(out) + "\n")
print(f"{len(rows)} trades written: trades-by-day.md ({len(out)} lines), trades-by-day.csv")
print({sid: (sum(1 for x in rows if x['strategy'] == sid), round(sum(x['net'] for x in rows if x['strategy'] == sid))) for sid in IDS})
print("\nS8:")
for x in rows:
    if x["strategy"] == "S8_ADAPTIVE":
        print(f"{x['date'][8:]} | {x['entry'][:5]} | {x['option']} | {x['lots']} | {x['buy']} → {x['sell']} | {x['exit'][:5]} | {x['why']} | {money(x['net'])} | {money(x['day_so_far'])}{' STOP' if x['stop_reached'] else ''} | {x['playbook']} | {x['market_at_entry']}")
