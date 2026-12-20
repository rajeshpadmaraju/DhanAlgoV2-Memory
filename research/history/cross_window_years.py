"""The same rule (EMA50/SMA200 cross today 10:00-14:30, then the strategy's signal on that side) on 2025 and on 2026."""
import datetime as dt
src = open("/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/history/cross_then_signal_from_2025.py").read().split("for s in (")[0]
src = src.replace('if day.startswith("2026"):', 'if day[:4] in ("2025", "2026"):')
src = src.replace('i = trend(t["e"])[1]; j = last_cross[i]', 'i = trend(t["e"])[1]\n                if i is None or None in (e50[i], s200[i]):\n                    SKIPPED.append(t); continue\n                j = last_cross[i]')
SKIPPED = []
exec(src)
hm = lambda i: dt.datetime.utcfromtimestamp(times[i]).strftime("%H:%M")
ok = lambda x: x["agree"] and x["today"] and "10:00" <= hm(x["cross"]) < "14:30"
print(f"trades without a trend reading (skipped): {len(SKIPPED)}")
print(f"NIFTY 1m: {dt.datetime.utcfromtimestamp(times[0]):%d %b %Y} .. {dt.datetime.utcfromtimestamp(times[-1]):%d %b %Y}")
for year in ("2025", "2026"):
    for s in ("S8_ADAPTIVE", "S12_SNAP_BACK"):
        xs = [x for x in rows if x["s"] == s and x["day"].startswith(year)]
        took = [x for x in xs if ok(x)]
        print(f"== {year} {s} ==")
        print(line("all trades", xs))
        print(line("RULE: cross today 10:00-14:30 -> same-side signal", took))
        print(line("  ...CE", [x for x in took if x["ot"] == "CE"]))
        print(line("  ...PE", [x for x in took if x["ot"] == "PE"]))
    print()
