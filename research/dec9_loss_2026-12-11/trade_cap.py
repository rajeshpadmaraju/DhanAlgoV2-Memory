"""
Would a loss cap PER TRADE have helped? Close a fade at market once it is down X rupees per lot
(X / 65 option points below the buy price), checked on every tick. 8 days, 10 lots, day stop on.
S8's expiry-morning trades keep their own 20% stop.
"""
import sys; sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/adaptive_2026-12-10")
from s8_backtest import *
from app.modules.strategies import engine as engine_mod
from app.modules.strategies import s8_adaptive as s8mod
ORIG = engine_mod.StrategyEngine._price_exit
HITS = []

def with_cap(strategy, cap):
    def capped(self, trade, cur, bid=0.0):
        if cap and trade.strategy == strategy and not s8mod.is_momentum(trade):
            if (trade.entry_price - cur) * trade.lot_size >= cap:
                return "sl_premium"
        return ORIG(self, trade, cur, bid)
    engine_mod.StrategyEngine._price_exit = capped
    try: return all_days(strategy, day_stop=1000)
    finally: engine_mod.StrategyEngine._price_exit = ORIG

print("per day:                                                    " + " ".join(f"{d[5:]:>7s}" for d in DAYS))
for strategy in ("S1_FADE_V2", "S1_FADE_V4", "S1_FADE_V5", "S8_ADAPTIVE"):
    base = None
    for cap in (0, 750, 1000, 1250, 1500, 2000, 2500):
        pd = with_cap(strategy, cap)
        ts = [t for d in DAYS for t in pd[d]]
        worst_trade = min(t.net_pnl for t in ts)
        capped_n = sum(1 for t in ts if t.exit_reason == "sl_premium")
        if base is None: base = pd
        better = sum(net(pd[d]) > net(base[d]) + 1 for d in DAYS); worse = sum(net(pd[d]) < net(base[d]) - 1 for d in DAYS)
        label = f"{strategy[-9:]:9s} cap {'none' if not cap else f'{cap:,}/lot ({cap/65:.1f} pts)'}"
        print(f"{label:34s} {total(pd):+9,.0f} ({total(pd)-total(base):+8,.0f}) trades {len(ts):3d} stopped {capped_n:2d} worst trade {worst_trade:+8,.0f} worst day {min(net(v) for v in pd.values()):+8,.0f} days better/worse {better}/{worse} | "
              + " ".join(f"{net(pd[d]):+7,.0f}" for d in DAYS))
    print()
