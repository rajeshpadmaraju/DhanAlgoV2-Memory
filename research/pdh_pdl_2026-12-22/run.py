"""Previous day high / low (PDH / PDL) test on our own recorded December days (3-21 Dec 2026).

Event: the first time in a day NIFTY reaches yesterday's high or low (09:16-15:00), by tick.
Approach side: from below (price was under the level) or from above (gap open past it, coming back).

Two ways to trade the same touch, ATM option of the nearest expiry (the recorded chain's expiry):
  BOUNCE  the level holds: from below -> buy PE, from above -> buy CE
  BREAK   the level gives way: from below -> buy CE, from above -> buy PE
Entry variants:
  touch    buy at the first tick on the level
  confirm  wait for a 1-minute close on the expected side (bounce: back on the approach side,
           break: past the level), at most 15 minutes after the touch; buy at that minute's end
Exits (each tested separately): hold 15 / 30 / 60 min, hold to 15:15, NIFTY points stop/target
(15/30, 20/40) checked on every tick, capped at 15:15.
Prices: option ltp from the recorded ticks (fallback: the 30 s chain snapshot), +0.5% on the buy,
-0.5% on the sell like the paper engine; Dhan charges; 5 lots of 65.
"""
from __future__ import annotations

import bisect, csv, glob, gzip, json, os, sys, datetime as dt
from collections import defaultdict

sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
from app.modules.strategies.charges import compute_charges  # noqa: E402

B = "/Users/rajesh/Developer/DhanAlgoBackendV2/data"
LOTS, LOT = 5, 65
QTY = LOTS * LOT
SLIP = 0.005
IST = dt.timedelta(hours=5, minutes=30)


def files(prefix, ext):
    f = {}
    for d in [f"{B}/recordings", f"{B}/server/research_recordings", f"{B}/server/recordings"]:
        for p in glob.glob(f"{d}/{prefix}-*{ext}"):
            day = os.path.basename(p)[len(prefix) + 1:len(prefix) + 11]
            if os.path.getsize(p) > 1000 and (day not in f or os.path.getsize(p) > os.path.getsize(f[day])):
                f[day] = p
    return f


def sec(ms):  # seconds since midnight IST from epoch ms
    t = dt.datetime.utcfromtimestamp(ms / 1000) + IST
    return t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6


def hhmm(s):
    return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}"


def load_day(day, tick_path, snap_path):
    nifty_t, nifty_p = [], []
    opt = defaultdict(lambda: ([], []))
    with gzip.open(tick_path, "rt") as fh:
        r = csv.reader(fh); next(r)
        for recv, sid, ltp, *_ in r:
            s = sec(int(recv))
            if s < 9 * 3600 + 15 * 60 or s >= 15 * 3600 + 30 * 60:
                continue
            p = float(ltp)
            if sid == "13":
                nifty_t.append(s); nifty_p.append(p)
            else:
                a = opt[sid]; a[0].append(s); a[1].append(p)
    snaps, sidmap = [], {}
    with open(snap_path) as fh:
        for line in fh:
            j = json.loads(line)
            t = dt.datetime.fromisoformat(j["ts"])
            s = t.hour * 3600 + t.minute * 60 + t.second
            row = {}
            for pt in j["points"]:
                k = int(pt["strike"])
                row[(k, "CE")] = pt.get("ce_ltp"); row[(k, "PE")] = pt.get("pe_ltp")
                sidmap[(k, "CE")] = str(pt.get("ce_sid")); sidmap[(k, "PE")] = str(pt.get("pe_sid"))
            snaps.append((s, row))
    return nifty_t, nifty_p, opt, snaps, sidmap


class Day:
    def __init__(self, day, tick_path, snap_path):
        self.day = day
        self.nt, self.np, self.opt, self.snaps, self.sidmap = load_day(day, tick_path, snap_path)
        self.snap_t = [s for s, _ in self.snaps]

    def nifty_at(self, s):
        i = bisect.bisect_right(self.nt, s) - 1
        return self.np[max(i, 0)]

    def opt_price(self, strike, typ, s, after=True):
        """(price, source): first tick at/after s (within 10 s), else the last snapshot at/before s."""
        sid = self.sidmap.get((strike, typ))
        if sid in self.opt:
            ts, ps = self.opt[sid]
            i = bisect.bisect_left(ts, s)
            if i < len(ts) and ts[i] - s <= 10:
                return ps[i], "tick"
            if i > 0 and s - ts[i - 1] <= 10:
                return ps[i - 1], "tick"
        i = bisect.bisect_right(self.snap_t, s) - 1
        if i >= 0:
            v = self.snaps[i][1].get((strike, typ))
            if v:
                return v, "snap"
        return None, "none"

    def minute_closes(self):
        out = {}
        for s, p in zip(self.nt, self.np):
            out[int(s // 60)] = p  # last tick of each minute
        return out


def ohlc(d):
    return d.np[0], max(d.np), min(d.np), d.np[-1]


EXITS = ["15m", "30m", "60m", "1515", "pts15/30", "pts20/40"]
END = 15 * 3600 + 15 * 60


def exit_time(d, s0, side_sign, rule):
    """side_sign +1 = trade wins when NIFTY rises (CE), -1 = PE. Returns exit second."""
    if rule.endswith("m"):
        return min(s0 + int(rule[:-1]) * 60, END)
    if rule == "1515":
        return END
    stop, tgt = map(float, rule[3:].split("/"))
    n0 = d.nifty_at(s0)
    i = bisect.bisect_right(d.nt, s0)
    while i < len(d.nt) and d.nt[i] < END:
        mv = (d.np[i] - n0) * side_sign
        if mv <= -stop or mv >= tgt:
            return d.nt[i]
        i += 1
    return END


def trade(d, s_in, typ, rule):
    n0 = d.nifty_at(s_in)
    strike = int(round(n0 / 50) * 50)
    p_in, src_in = d.opt_price(strike, typ, s_in)
    s_out = exit_time(d, s_in, 1 if typ == "CE" else -1, rule)
    p_out, src_out = d.opt_price(strike, typ, s_out)
    if p_in is None or p_out is None:
        return None
    buy, sell = p_in * (1 + SLIP), p_out * (1 - SLIP)
    gross = (sell - buy) * QTY
    ch = compute_charges(buy * QTY, sell * QTY, 2)["total"]
    return dict(strike=strike, typ=typ, t_in=hhmm(s_in), t_out=hhmm(s_out), p_in=p_in, p_out=p_out,
                gross=gross, net=gross - ch, src=src_in + "/" + src_out)


def events(d, pdh, pdl):
    """First touch of each level after 09:16, up to 15:00."""
    ev = []
    start, stop = 9 * 3600 + 16 * 60, 15 * 3600
    for name, lvl in (("PDH", pdh), ("PDL", pdl)):
        side0 = "below" if d.nifty_at(start - 1) < lvl else "above"
        for s, p in zip(d.nt, d.np):
            if s < start:
                continue
            if s >= stop:
                break
            if (side0 == "below" and p >= lvl) or (side0 == "above" and p <= lvl):
                ev.append(dict(level=name, lvl=lvl, side=side0, s=s))
                break
    return ev


def confirm_time(d, e, kind):
    """kind 'bounce': a 1-min close back on the approach side; 'break': a close past the level."""
    mc = d.minute_closes()
    m0 = int(e["s"] // 60)
    for m in range(m0, m0 + 15):
        if m not in mc or m * 60 + 60 > 15 * 3600:
            continue
        c = mc[m]
        below = c < e["lvl"]
        want_below = (e["side"] == "below") == (kind == "bounce")
        if below == want_below:
            return m * 60 + 60
    return None


def main():
    ticks, snaps = files("ticks", ".csv.gz"), files("snapshots", ".jsonl")
    days = sorted(set(ticks) & set(snaps))
    prev = {"2026-12-03": (25813.85, 25536.8)}  # 2 Dec from Dhan's 1-minute candles (ticks start 3 Dec; the option history's spot column misses the 09:15 high)
    rows, moves = [], []
    for day in days:
        d = Day(day, ticks[day], snaps[day])
        o, h, l, c = ohlc(d)
        if day in prev:
            pdh, pdl = prev[day]
            for e in events(d, pdh, pdl):
                n0 = e["lvl"]
                sign = 1 if e["side"] == "below" else -1  # + = the move went through the level
                mv = {k: (d.nifty_at(min(e["s"] + k * 60, END)) - n0) * sign for k in (5, 15, 30, 60)}
                win = [(p - n0) * sign for s, p in zip(d.nt, d.np) if e["s"] <= s <= e["s"] + 1800]
                moves.append(dict(day=day, **e, t=hhmm(e["s"]), open=o, **{f"m{k}": v for k, v in mv.items()},
                                  through30=max(win), back30=-min(win)))
                for kind in ("bounce", "break"):
                    if kind == "bounce":
                        typ = "PE" if e["side"] == "below" else "CE"
                    else:
                        typ = "CE" if e["side"] == "below" else "PE"
                    for entry in ("touch", "confirm"):
                        s_in = e["s"] if entry == "touch" else confirm_time(d, e, kind)
                        if s_in is None:
                            continue
                        for rule in EXITS:
                            t = trade(d, s_in, typ, rule)
                            if t:
                                rows.append(dict(day=day, level=e["level"], side=e["side"], kind=kind,
                                                 entry=entry, rule=rule, **t))
        prev_next = (h, l)
        idx = days.index(day)
        if idx + 1 < len(days):
            prev[days[idx + 1]] = prev_next
        print(day, f"O {o} H {h} L {l} C {c}", "PDH/PDL", prev.get(day), file=sys.stderr)
    json.dump(dict(rows=rows, moves=moves, days=days), open(os.path.join(os.path.dirname(__file__), "results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
