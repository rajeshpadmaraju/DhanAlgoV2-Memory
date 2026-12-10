"""
Strategy 8 (Adaptive Picker) on the 8 recorded days: full engine replay, 10 lots, ticks where recorded.
Previous-day levels and the yardstick come from the days before each day, as they would live.
Every variant changes ONE setting from the default, to show how much the result depends on it.
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/profit_target_2026-12-10")
import lib
from lib import *
import collections, copy
from app.modules.strategies.context import MarketContext
from app.modules.strategies import s8_adaptive as s8
S8 = "S8_ADAPTIVE"

# Prime: every day's summary, so a day's run starts with the summaries of the days before it.
PRIMED = MarketContext()
for d in DAYS:
    snaps, _, vix = market(d); v = dict(vix)
    for s in snaps: PRIMED.observe(s, None)

_orig_run = lib._run
async def _run_with_context(day, strategies):
    snaps, candles, vix = market(day); ticks = load_ticks(day)
    store = InMemoryStrategyStore(); eng = ReplayEngine(store, candles, vix, strategies)
    eng.context = MarketContext(); eng.context.days = {k: copy.deepcopy(v) for k, v in PRIMED.days.items() if k < day}
    prev = None
    for snap in snaps:
        cur = datetime.fromisoformat(snap.ts).timestamp()
        if ticks and prev is not None and eng.open_trades:
            feed = []
            for sid in {t.security_id for t in eng.open_trades if t.security_id and t.strategy != cfg.S6_STRATEGY_ID}:
                ts, px = ticks.get(sid, ([], []))
                a, b = bisect.bisect_right(ts, prev), bisect.bisect_right(ts, cur)
                feed += [(ts[i], sid, px[i]) for i in range(a, b)]
            for t_, sid, px in sorted(feed):
                if any(t.security_id == sid for t in eng.open_trades):
                    await eng.apply_tick_price(sid, px, datetime.fromtimestamp(t_, tz=IST))
        await eng.process_snapshot(snap, datetime.fromisoformat(snap.ts))
        prev = cur
    LAST["signals"] = store.signals
    return sorted(store.closed, key=lambda t: t.entry_time)
LAST = {}
lib._run = _run_with_context

def s8_days(day_stop=1000, **settings):
    keep = {k: getattr(cfg, k) for k in settings}
    for k, v in settings.items(): setattr(cfg, k, v)
    try: return all_days(S8, day_stop=day_stop)
    finally:
        for k, v in keep.items(): setattr(cfg, k, v)

def row(label, pd):
    ts = [t for d in DAYS for t in pd[d]]
    print(f"{label:52s} {total(pd):+9,.0f} trades {len(ts):3d} win {sum(t.net_pnl > 0 for t in ts)/max(len(ts),1):4.0%} worst {min(net(v) for v in pd.values()):+8,.0f} "
          f"days up/down {sum(net(v) > 0 for v in pd.values())}/{sum(net(v) < 0 for v in pd.values())} | " + " ".join(f"{net(pd[d]):+7,.0f}" for d in DAYS))

if __name__ == "__main__":
    for ds in (1000, 0):
        print(f"\n######## day stop {'ON (1,000 per lot; S7 its own 2,000)' if ds else 'OFF'}     per day: " + " ".join(f"{d[5:]:>7s}" for d in DAYS))
        for sid in (V2, V4, "S7_EXPIRY_SCALP"):
            row(f"for comparison: {sid}", all_days(sid, day_stop=ds))
        base = s8_days(ds); row("S8 as built (defaults)", base)
        for label, kw in [
            ("one-way market: stand aside", dict(S8_TREND_MODE="aside")),
            ("one-way market: ignored (fade both sides)", dict(S8_TREND_MODE="both")),
            ("no quiet playbook (every fade runs)", dict(S8_QUIET_TARGET_PCT=0.0)),
            ("quiet target 3%", dict(S8_QUIET_TARGET_PCT=0.03)),
            ("quiet target 7%", dict(S8_QUIET_TARGET_PCT=0.07)),
            ("quiet target 10%", dict(S8_QUIET_TARGET_PCT=0.10)),
            ("quiet below 1.25 units", dict(S8_QUIET_RANGE_UNITS=1.25)),
            ("quiet below 2 units", dict(S8_QUIET_RANGE_UNITS=2.0)),
            ("every fade is quiet (target always)", dict(S8_QUIET_RANGE_UNITS=99.0)),
            ("against rule off", dict(S8_AGAINST_UNITS=0.0)),
            ("against 0.35 units", dict(S8_AGAINST_UNITS=0.35)),
            ("against 0.75 units", dict(S8_AGAINST_UNITS=0.75)),
            ("dead below 0.8 units", dict(CTX_DEAD_RANGE_UNITS=0.8)),
            ("dead below 1.2 units", dict(CTX_DEAD_RANGE_UNITS=1.2)),
            ("trend needs score 2", dict(CTX_TREND_SCORE=2)),
            ("trend needs score 4", dict(CTX_TREND_SCORE=4)),
            ("no momentum playbook on expiry days", dict(S8_MOMENTUM_ENABLED=False)),
            ("momentum at full size", dict(S8_MOMENTUM_SIZE=1.0)),
            # Tested on 10 Dec and removed from the strategy: "sell a fade when a trend forms against it"
            # made +32,125 (worst day -27,430) with the day stop and +40,007 (worst -19,548) without.
            ("fixed yardstick 40 (no adapting)", dict(CTX_UNIT_MIN=40.0, CTX_UNIT_MAX=40.0)),
        ]:
            row("  " + label, s8_days(ds, **kw))
        if ds:
            print("\n  S8 defaults, by playbook:")
            by = collections.defaultdict(list)
            for d in DAYS:
                for t in base[d]: by[t.signal_type.split("_")[1]].append(t)
            for k, ts in by.items():
                print(f"     {k:6s} {len(ts):2d} trades, win {sum(t.net_pnl > 0 for t in ts)/len(ts):4.0%}, net {sum(t.net_pnl for t in ts):+9,.0f}, avg {sum(t.net_pnl for t in ts)/len(ts):+7,.0f}, exits {dict(collections.Counter(t.exit_reason for t in ts))}")
            print("\n  S8 defaults, by regime at entry:")
            byr = collections.defaultdict(list)
            for d in DAYS:
                for t in base[d]:
                    note = next((n for n in t.notes if n.startswith("Context:")), "Context: expiry momentum")
                    byr[note[9:].split(" ")[0] if "expiry" not in note else "EXPIRY"].append(t)
            for k, ts in byr.items():
                print(f"     {k:10s} {len(ts):2d} trades, win {sum(t.net_pnl > 0 for t in ts)/len(ts):4.0%}, net {sum(t.net_pnl for t in ts):+9,.0f}")
            print("\n  S8 defaults, every trade:")
            for d in DAYS:
                for t in base[d]:
                    ctxnote = next((n for n in t.notes if n.startswith("Context:")), "")
                    print(f"     {d[5:]} {t.signal_type:11s} {t.lots:2d} lots {fmt(t)} | {ctxnote[9:90]}")
