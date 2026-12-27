"""Checks on report.py: is the GIFT Nifty series clean (contract roll-over jumps), and the totals per trade."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(__file__.rsplit("/", 1)[0] + "/report.py").read().split('print("\\n== 1.')[0])
d = [x for x in DAYS if FACT[x]["gm"] is not None]
diff = sorted(d, key=lambda x: -abs(FACT[x]["gm"] - FACT[x]["gap"]))
print("GIFT overnight move minus NIFTY opening gap, the 12 largest differences (a contract roll-over would show as a jump):")
for x in diff[:12]: print(f"  {x}  GIFT {FACT[x]['gm']:+.2f}%  gap {FACT[x]['gap']:+.2f}%")
print("  difference under 0.10% on", sum(abs(FACT[x]['gm'] - FACT[x]['gap']) < .10 for x in d), "of", len(d), "days")
dis = [x for x in d if FACT[x]["G1"] != FACT[x]["G3"]]
print(f"  days where G1 and G3 disagree: {len(dis)}; of them GIFT move under 0.10%: {sum(abs(FACT[x]['gm']) < .10 for x in dis)}")
S = sorted({t["s"] for x in R for t in R[x]["all"]})
print("\nAll 17 strategies together (trades, total, per trade):")
for y in ("2025", "2026"):
    for name, pick in (("as built", lambda x: "all"), ("WITH G1", lambda x: {"UP": "CE", "DOWN": "PE"}.get(FACT[x]["G1"])), ("AGAINST G1", lambda x: {"UP": "PE", "DOWN": "CE"}.get(FACT[x]["G1"]))):
        v = [t["net"] for x in DAYS if x[:4] == y and pick(x) for t in R[x][pick(x)]]
        print(f"  {y} {name:11s} {len(v):6d} trades {sum(v) / 1000:+9.0f}k {sum(v) / len(v):+7,.0f} a trade, won {sum(n > 0 for n in v) / len(v):.0%}")
print("\nCall buys and put buys by the day's G1 direction, all strategies (per trade):")
for y in ("2025", "2026"):
    for g in ("UP", "DOWN"):
        for side in ("CE", "PE"):
            v = [t["net"] for x in DAYS if x[:4] == y and FACT[x]["G1"] == g for t in R[x][side]]
            print(f"  {y} GIFT {g:4s} day, {'call' if side == 'CE' else 'put '} buys: {len(v):5d} trades {sum(v) / len(v):+7,.0f} a trade")
