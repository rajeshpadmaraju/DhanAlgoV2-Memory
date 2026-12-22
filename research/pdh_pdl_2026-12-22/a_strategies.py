"""Backtest of the built paper strategies A1-A6 on the 1-minute history (2025 and 2026 to 15 Dec).

Same rule and limits as app/modules/strategies/a_levels.py:
  touch  first 1-minute candle 09:16-14:59 whose high (from below) / low (from above) reaches
         yesterday's high / low (Dhan's own 1-minute candles); side = where the 09:15 candle closed
  wall   rank of the best strike within 50 points of the level among that side's OI at the minute
         before the touch (calls above spot from below, puts below spot from above);
         rank <= 3 -> BREAK, else BOUNCE
  entry  A1/A2/A3/A5/A6 at the open of the minute after the touch;
         A4 at the open of the minute after the first 1-minute close on the expected side
         (touch minute included, within 15 minutes, entry by 15:00)
  strike ATM at the entry signal (that minute's close, nearest 50)
  exit   A1/A4 60 min, A2 30 min, A3 15 min, A5 NIFTY 15 against / 30 for, A6 20 / 40
         (points from NIFTY at entry, checked on each minute's close, out at the next open), 15:15
  limits one trade per level per day; no entry from 13:00 on expiry day;
         day stop: no new entry once the day's closed trades are down Rs 1,000 per lot
  money  10 lots x 65 (the server's paper size), 0.5% slippage each side, Dhan charges
"""
import os, sys
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from history import nifty, ffill, wall_rank, opt, END  # noqa: E402
from bench import ALL, day, charges  # noqa: E402  (history.py puts bench on the path)

LOTS = 10
QTY, SLIP, DAY_STOP = LOTS * 65, 0.005, 1000 * LOTS
EXPIRY_BLOCK = 225          # 13:00 as minute index from 09:15
LAST_ENTRY = 345            # 15:00
EXITS = {"A1": ("hold", 60), "A2": ("hold", 30), "A3": ("hold", 15), "A4": ("hold", 60),
         "A5": ("pts", 15, 30), "A6": ("pts", 20, 40)}


def exit_at(c, e, sign, rule):
    if rule[0] == "hold":
        return min(e + rule[1], END)
    n0 = c[e, 0]
    for q in range(e, END):
        mv = (c[q, 3] - n0) * sign
        if mv <= -rule[1] or mv >= rule[2]:
            return min(q + 1, END)
    return END


def main():
    C = nifty()
    days = [x for x in ALL if x[:4] in ("2025", "2026") and x in C]
    trades, skipped = [], defaultdict(int)
    for a, b in zip(days, days[1:]):
        p, c = ffill(C[a]), ffill(C[b])
        if np.isnan(p[:, 1]).all() or np.isnan(c[0, 3]):
            skipped["no nifty"] += 1; continue
        try:
            z = day(b)
        except Exception:
            skipped["no options"] += 1; continue
        expiry = z.dte == 0
        cands = defaultdict(list)          # strategy -> [(entry minute, level, typ, strike, kind)]
        for name, lvl in (("PDH", np.nanmax(p[:, 1])), ("PDL", np.nanmin(p[:, 2]))):
            side = "below" if c[0, 3] < lvl else "above"
            t = next((m for m in range(1, 345) if (side == "below" and c[m, 1] >= lvl) or (side == "above" and c[m, 2] <= lvl)), None)
            if t is None:
                continue
            rank = wall_rank(z, t - 1, side, lvl)
            if rank is None:
                skipped["no OI"] += 1; continue
            kind = "BREAK" if rank <= 3 else "BOUNCE"
            typ = "CE" if (side == "below") == (kind == "BREAK") else "PE"
            expect_below = (side == "below") != (kind == "BREAK")   # where NIFTY should close
            for s in ("A1", "A2", "A3", "A5", "A6"):
                cands[s].append((t + 1, name, typ, round(c[t, 3] / 50) * 50, kind, rank))
            m = next((q for q in range(t, t + 15) if (c[q, 3] < lvl) == expect_below), None)
            if m is not None and m + 1 <= LAST_ENTRY:
                cands["A4"].append((m + 1, name, typ, round(c[m, 3] / 50) * 50, kind, rank))
        for s, cs in cands.items():
            done = []                       # (exit minute, net)
            for e, name, typ, k, kind, rank in sorted(cs):
                if expiry and e >= EXPIRY_BLOCK:
                    skipped[f"{s} expiry afternoon"] += 1; continue
                if sum(n for x, n in done if x <= e) <= -DAY_STOP:
                    skipped[f"{s} day stop"] += 1; continue
                p_in = opt(z, k, typ, e, "open")
                if np.isnan(p_in) or p_in < 5:
                    skipped[f"{s} no price"] += 1; continue
                x = exit_at(c, e, 1 if typ == "CE" else -1, EXITS[s])
                p_out = opt(z, k, typ, min(x, 374), "open")
                if np.isnan(p_out):
                    skipped[f"{s} no exit price"] += 1; continue
                buy, sell = p_in * (1 + SLIP), max(0.05, p_out * (1 - SLIP))
                net = (sell - buy) * QTY - charges(buy * QTY, sell * QTY, 2)
                done.append((x, net))
                trades.append(dict(s=s, day=b, level=name, kind=kind, rank=rank, typ=typ, strike=k, e=e, x=x,
                                   p_in=p_in, p_out=p_out, net=net))
    print("skipped", dict(skipped))

    def period(x):
        if x < "2026-01-01": return "2025"
        if x < "2026-12-01": return "2026 Jan-Nov"
        return "2026 Dec 1-15"

    print(f"\nA1-A6 on the 1-minute history, {LOTS} lots, after charges")
    print(f"  {'':4} {'period':14} {'n':>4} {'won':>5} {'net':>10} {'per trade':>9} {'w/o best 2':>10} {'worst day':>10} {'max drawdown':>12}")
    for s in EXITS:
        for per in ("2025", "2026 Jan-Nov", "2026 Dec 1-15", "all"):
            xs = [t for t in trades if t["s"] == s and (per == "all" or period(t["day"]) == per)]
            if not xs:
                continue
            nets = np.array([t["net"] for t in xs])
            byday = defaultdict(float)
            for t in xs:
                byday[t["day"]] += t["net"]
            eq = np.cumsum([byday[d] for d in sorted(byday)])
            dd = float(np.max(np.maximum.accumulate(np.concatenate([[0], eq]))[1:] - eq))
            print(f"  {s:4} {per:14} {len(xs):4} {np.mean(nets > 0):5.0%} {nets.sum():10.0f} {nets.mean():9.0f} "
                  f"{np.sort(nets)[:-2].sum():10.0f} {min(byday.values()):10.0f} {dd:12.0f}")
        print()

    print("by month (net, all six)")
    months = sorted({t["day"][:7] for t in trades})
    print("  month   " + "".join(f"{s:>9}" for s in EXITS))
    for mo in months:
        print(f"  {mo} " + "".join(f"{sum(t['net'] for t in trades if t['s'] == s and t['day'][:7] == mo):9.0f}" for s in EXITS))
    print(f"  months positive: " + "  ".join(
        f"{s} {sum(sum(t['net'] for t in trades if t['s'] == s and t['day'][:7] == mo) > 0 for mo in months)}/{len(months)}" for s in EXITS))

    print("\nA1 by wall reading (net, n)")
    for per in ("2025", "2026 Jan-Nov", "2026 Dec 1-15"):
        for kind in ("BREAK", "BOUNCE"):
            xs = [t["net"] for t in trades if t["s"] == "A1" and t["kind"] == kind and period(t["day"]) == per]
            print(f"  {per:14} {kind:6} n {len(xs):3}  won {np.mean(np.array(xs) > 0) if xs else 0:4.0%}  net {sum(xs):10.0f}")
    import pickle
    pickle.dump(trades, open(os.path.join(HERE, "a_strategies_trades.pkl"), "wb"))


if __name__ == "__main__":
    main()
