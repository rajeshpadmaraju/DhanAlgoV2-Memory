"""
Run the real engine on Dhan's 1-minute option history (data/server/history/nifty_1m).
Each minute gives two 30s snapshots, with no look-ahead: at the minute's end (its close and OI) and 30s later
(next minute's open, same OI: live OI also changes once a minute). Between them the next bar's open/extremes/close are
fed as ticks for stops, targets and resting limits. Change in OI: against the previous day's last OI of the strike (same
expiry), else the day's first. Quantity 650 for every year (10 of today's lots); OI in lots of its time.
"""
import asyncio, copy, csv, gzip, glob, logging, sys, bisect, datetime as d, pickle, os
from collections import defaultdict
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"; sys.path.insert(0, B); logging.disable(logging.CRITICAL)
from app.modules.strategies import config as cfg
from app.modules.strategies.context import MarketContext
from app.modules.strategies.indicators import Snapshot, StrikePoint, compute_pcr
from app.modules.strategies.replay import InMemoryStrategyStore, ReplayEngine, candles_from_snapshots, to_chart_epoch
cfg.ENFORCE_STRATEGY_LIMITS = False; cfg.TRADE_LOTS_OVERRIDE = 10; cfg.DAY_STOP_LOSS_PER_LOT = 1000.0
HIST = B + "/data/server/history/nifty_1m"; IST = d.timezone(d.timedelta(hours=5.5)); HALF = .0012
DAYS = [os.path.basename(f)[:10] for f in sorted(glob.glob(HIST + "/*.gz"))]
DAYS = [x for x in DAYS if x != "2025-10-21"]                                  # evening special session only
def expiries():
    out = {}; T = set(DAYS)
    for x in DAYS:
        e = d.date.fromisoformat(x)
        while True:
            wd = 3 if e < d.date(2025, 9, 1) else 1
            if e.weekday() == wd:
                r = e
                while r.isoformat() not in T and r.isoformat() >= x and r.isoformat() <= DAYS[-1]: r -= d.timedelta(days=1)
                if r.isoformat() >= x: out[x] = r.isoformat(); break
            e += d.timedelta(days=1)
    return out
EXP = expiries(); CACHE = B + "/data/server/history/cache"; os.makedirs(CACHE, exist_ok=True)
def raw(day):
    m = defaultdict(dict); lot = 65 if day >= "2025-12-31" else 75
    for r in csv.DictReader(gzip.open(f"{HIST}/{day}.csv.gz", "rt")):
        m[int(r["ts"])].setdefault(float(r["strike"]), {})[r["type"]] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]), round(float(r["oi"]) / lot), float(r["volume"]), float(r["iv"] or 0), float(r["spot"]))
    return m
def last_oi(m):
    o = {}
    for t in sorted(m):
        for k, v in m[t].items():
            for s, x in v.items(): o[(k, s)] = x[4]
    return o
def load(day):
    f = f"{CACHE}/{day}.pkl"
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    m = raw(day); i = DAYS.index(day); prev = last_oi(raw(DAYS[i - 1])) if i and EXP[DAYS[i - 1]] == EXP[day] else {}
    T = [t for t in sorted(m) if (t + 19800) % 86400 < 15.5 * 3600]; first = {}; snaps = []; bars = defaultdict(list)
    for t in T:
        for k, v in m[t].items():
            for s, x in v.items(): first.setdefault((k, s), prev.get((k, s), x[4])); bars[f"{k:.0f}{s}"].append((t, x[0], x[1], x[2], x[3]))
    def mk(ts, oi_row, px_row, j):
        pts = {}
        for k, v in oi_row.items():
            if "CE" not in v or "PE" not in v: continue
            q = px_row.get(k, v); ce = (q.get("CE") or v["CE"])[j if k in px_row else 3]; pe = (q.get("PE") or v["PE"])[j if k in px_row else 3]
            h = lambda p: max(.05, p * HALF)
            pts[k] = StrikePoint(strike=k, ce_oi=v["CE"][4], pe_oi=v["PE"][4], ce_chg=v["CE"][4] - first[(k, "CE")], pe_chg=v["PE"][4] - first[(k, "PE")], ce_vol=int(v["CE"][5]), pe_vol=int(v["PE"][5]),
                ce_ltp=ce, pe_ltp=pe, ce_ask=round(ce + h(ce), 2), pe_ask=round(pe + h(pe), 2), ce_bid=round(ce - h(ce), 2), pe_bid=round(pe - h(pe), 2), ce_iv=v["CE"][6], pe_iv=v["PE"][6], ce_sid=f"{k:.0f}CE", pe_sid=f"{k:.0f}PE")
        if not pts: return
        spot = next(iter(next(iter(oi_row.values())).values()))[7]      # the minute-end NIFTY value; px_row's would be 30s in the future
        snaps.append(Snapshot(ts=d.datetime.fromtimestamp(ts, IST).isoformat(), epoch=to_chart_epoch(ts), spot=spot, atm=min(pts, key=lambda k: abs(k - spot)), pcr=compute_pcr(pts), expiry=EXP[day], points=pts))
    for a, b in zip(T, T[1:] + [None]):
        mk(a + 60, m[a], m[a], 3)
        if b == a + 60: mk(a + 90, m[a], m[b], 0)
    out = (snaps, dict(bars)); pickle.dump(out, open(f, "wb")); return out
def ticks(bars, sid, a, b):
    """pseudo ticks of `sid` in (a, b]: every 2s along open - extreme - extreme - close"""
    v = bars.get(sid, []); i = max(bisect.bisect_left(v, (a - 60,)), 0); o = []
    for t, O, H_, L, C in v[i:i + 3]:
        w = ((0, O), (20, L if C >= O else H_), (40, H_ if C >= O else L), (60, C))      # a gradual path: a stop fills near its level, not at the minute's low
        for (t1, p1), (t2, p2) in zip(w, w[1:]):
            for q in range(2, 21, 2):
                if a < t + t1 + q <= b: o.append((t + t1 + q, round(p1 + (p2 - p1) * q / 20, 2)))
    return o
CTX = {}
def prime(ctx, day): pass
async def _run(day, ids, ctxdays, use_ticks=True):
    snaps, bars = load(day); store = InMemoryStrategyStore(); e = ReplayEngine(store, candles_from_snapshots(snaps), [], ids)
    e.context = MarketContext(); e.context.days = ctxdays; prev = None
    for s in snaps:
        cur = d.datetime.fromisoformat(s.ts).timestamp()
        if use_ticks and prev and e.open_trades:
            fd = sorted((t, sid, p) for sid in {t.security_id for t in e.open_trades if t.security_id and t.strategy != cfg.S6_STRATEGY_ID} for t, p in ticks(bars, sid, prev, cur))
            for t, sid, p in fd:
                if any(x.security_id == sid for x in e.open_trades): await e.apply_tick_price(sid, p, d.datetime.fromtimestamp(t, IST))
        await e.process_snapshot(s, d.datetime.fromisoformat(s.ts)); prev = cur
    return sorted(store.closed, key=lambda t: t.entry_time), e.context.days
def context_days():
    f = CACHE + "/_context.pkl"
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    c = MarketContext()
    for x in DAYS:
        for s in load(x)[0]: c.observe(s, None)
    c.observe(Snapshot(ts="2027-01-01T09:15:00+05:30", epoch=0, spot=1, atm=1, pcr=1, expiry="", points={}), None) if False else None
    pickle.dump(c.days, open(f, "wb")); return c.days
def run(day, ids, use_ticks=True):
    allc = context_days(); ks = sorted(k for k in allc if k < day)[-12:]
    return asyncio.run(_run(day, ids, {k: copy.deepcopy(allc[k]) for k in ks}, use_ticks))[0]
