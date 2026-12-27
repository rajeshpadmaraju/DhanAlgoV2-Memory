"""
The user's idea (27 Dec 2026): read GIFT Nifty and the news before the open, decide the day's direction, and take a
strategy's signal only when it points the same way (up day: only call buys, down day: only put buys).

PLAN AND PASS MARK, written before any result.

Data, all real: Dhan's 1-minute GIFT Nifty candles (security 5024, gift_download.py), Dhan's 1-minute NIFTY candles,
Dhan's 1-minute option history. Days: every trading day of 2025 and 2026 that has all three. The user asked for 2026;
2025 is the second year a rule must also hold in. From 3 Dec 2026 the strategies were tuned on those very days.

News: there is no record of past news that can be scored without knowing what happened next. Overnight news is what
moves GIFT Nifty before 09:15, so the GIFT Nifty move stands for "GIFT Nifty and news" together.

Direction of the day, known before the first signal:
  G1 (main)  GIFT Nifty at 09:10 against GIFT Nifty at 15:30 of the previous NSE trading day: higher = up, lower = down.
  G2         G1, but only when the move is at least 0.25%; smaller = no direction, no trades that day.
  G3         NIFTY's 09:15 open against the previous day's last price (the opening gap).
  G4         G1, confirmed at 09:30: NIFTY at 09:30 is still on that side of the previous close; otherwise no trades.
             No trade before 09:30.

Method: the real engine as built (research/history/hist.py: 10 lots, day stop Rs 1,000 a lot, all charges), run on
every day three ways: as built, call buys only, put buys only (and the last two again with no entry before 09:30).
A refused signal is simply not taken, so the day stop and the "one open trade" rule act on the trades really taken.
Every rule above, its opposite, and any random choice of direction is then one of those two runs per day.
Strategies: the 19 of the two-year retest (all buy options: a call buy is "up", a put buy is "down").

Luck test: the G1 labels are dealt out again at random among the days of the year, 2,000 times; the real result must
beat 95% of them. This asks whether GIFT Nifty's direction adds anything over "trade one side only on each day".

PASS, per strategy: with G1 it makes money after charges in 2025 AND in 2026, t at least 2 on daily results over both
years, and beats 95% of random directions in each year. G2-G4 are side looks: 19 strategies x 4 rules gives about 4
chance passes at 5%, so a pass there alone is a lead, not a result. Nothing is built or changed in the app either way.
"""
import sys, pickle, os
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/history")
import hist
from hist import B, DAYS, run, context_days
from retest import IDS
from app.modules.strategies.replay import ReplayEngine

OUT = B + "/data/server/history/gift_direction.pkl"
GATE = {"side": None, "start": ""}
_orig = ReplayEngine._enter_trade


async def _gated(self, snap, strategy_id, signal_type, wall, option_type, wus, dd, vel, oim, vc, now, *a, **k):
    if GATE["side"] and (option_type.value != GATE["side"] or now.strftime("%H:%M") < GATE["start"]):
        return
    return await _orig(self, snap, strategy_id, signal_type, wall, option_type, wus, dd, vel, oim, vc, now, *a, **k)


ReplayEngine._enter_trade = _gated
RUNS = {"all": (None, ""), "CE": ("CE", ""), "PE": ("PE", ""), "CE0930": ("CE", "09:30"), "PE0930": ("PE", "09:30")}


def one(day):
    out = {}
    for name, (side, start) in RUNS.items():
        GATE["side"], GATE["start"] = side, start
        out[name] = [dict(s=t.strategy, sig=t.signal_type, e=t.entry_time, x=t.exit_time, ot=t.option_type.value, k=t.strike,
                          ep=t.entry_price, xp=t.exit_price, why=t.exit_reason, net=t.net_pnl) for t in run(day, IDS)]
    return day, out


if __name__ == "__main__":
    import time
    t0 = time.time(); context_days(); days = [x for x in DAYS if x >= "2025-01-01"]
    with ProcessPoolExecutor(8) as p: r = dict(p.map(one, days, chunksize=4))
    pickle.dump(r, open(OUT, "wb")); print(len(r), "days", round(time.time() - t0), "s", OUT)
    old = pickle.load(open(B + "/data/server/history/retest.pkl", "rb"))
    same = sum(1 for x in old if x in r and round(sum(t["net"] for t in old[x][0])) == round(sum(t["net"] for t in r[x]["all"])))
    print("as built, same day total as the 16 Dec retest:", same, "of", len(old), "days")
