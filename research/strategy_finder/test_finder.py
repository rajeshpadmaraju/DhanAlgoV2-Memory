"""Checks of the finder. Run: <backend>/.venv/bin/python -m pytest -q test_finder.py   (2025 data only)"""
import json, os, pickle, subprocess, sys, types
import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D          # noqa: E402
import simulate as S      # noqa: E402
import finder as F        # noqa: E402
from ideas import bollinger as BB  # noqa: E402

R = os.path.dirname(HERE)
TS = "/Users/rajesh/Documents/GitHub/DhanAlgoV2/src/lib/nifty50/indicators.ts"


@pytest.fixture(scope="module")
def P():
    p = F.load(*F.FIND)
    F.price(p, S.SLIP)
    p.skew_cut = F.skew_cut(p)
    return p


def test_indicators_match_the_website_chart(tmp_path):
    k = D.candles(D.nifty("2025-02-03", "2025-03-28"), 5)
    bars = [dict(time=int(i), open=o, high=h, low=lo, close=c) for i, (o, h, lo, c) in enumerate(zip(k["o"], k["h"], k["l"], k["c"]))]
    (tmp_path / "bars.json").write_text(json.dumps(bars))
    js = f"""import {{bollinger, ema, rsi, adx}} from {json.dumps(TS)}; import fs from 'fs';
      const b = JSON.parse(fs.readFileSync({json.dumps(str(tmp_path / 'bars.json'))})); const c = b.map(x => x.close);
      const a = bollinger(b), w = bollinger(b, 20, 2.5);
      console.log(JSON.stringify([a.mid, a.upper, a.lower, w.upper, w.lower, ema(c, 20), ema(c, 50), rsi(b), adx(b).adx]))"""
    out = subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", js], capture_output=True, text=True, check=True).stdout
    web = [np.array([np.nan if v is None else v for v in x], float) for x in json.loads(out)]
    m, u, lo = D.bollinger(k["c"]); _, u2, l2 = D.bollinger(k["c"], 20, 2.5)
    ours = [m, u, lo, u2, l2, D.ema(k["c"], 20), D.ema(k["c"], 50), D.rsi(k["c"]), D.adx(k["h"], k["l"], k["c"])]
    for a, b in zip(ours, web):
        assert len(a) == len(b) and (np.isnan(a) == np.isnan(b)).all()
        np.testing.assert_allclose(a, b, rtol=1e-9, atol=1e-6)


def test_signals_never_look_ahead():
    k = D.candles(D.nifty("2025-02-03", "2025-04-30"), 5)
    cut, g = 2500, np.random.default_rng(1)
    changed = {n: v.copy() for n, v in k.items()}
    for n in "ohlc":
        changed[n][cut:] = changed[n][cut:] * g.uniform(.9, 1.1, len(k["c"]) - cut)
    for st in BB.SETTINGS:
        a, b = BB.signal(st, k), BB.signal(st, changed)
        assert (a[:cut] == b[:cut]).all(), st
        assert (a[:cut] != 0).any(), st


def test_option_reads_use_the_minute_before():
    z = D.bench.Day("2025-06-10"); s = z.s.copy()
    a = D.option_reads(z, s)
    t = 200
    z.OI[t:], z.IV[t:], s[t:] = 1.0, 99.0, s[t:] + 500
    b = D.option_reads(z, s)
    for u, v in zip(a, b):
        np.testing.assert_array_equal(u[:t + 1], v[:t + 1])


def test_indicators_at_a_minute_are_from_finished_candles(P):
    """The 5-minute trend shown at 10:03 is the one of the candle that ended at 09:59."""
    k = P.candles[5]; i = 10
    tr = np.sign(D.ema(k["c"], 20) - D.ema(k["c"], 50))
    day = P.index[i]
    for m, end in ((48, 44), (49, 49), (53, 49)):
        j = np.nonzero((k["day"] == day) & (k["end"] == end))[0][0]
        assert P.trend[i, m] == tr[j]


def test_a_trade_is_filled_after_the_decision_and_priced_from_the_files(P):
    i, t = 40, 60
    z = D.bench.Day(P.days[i]); k = round(P.close[i, t] / 50) * 50
    for sd in (0, 1):
        assert P.bi[i, t, sd] == pytest.approx(z.O[t + 1, z.ki(k), sd])
        assert P.bo["30m"][i, t, sd] == pytest.approx(z.O[t + 31, z.ki(k), sd])
        assert P.bx["30m"][i, t, sd] == t + 31
    assert (P.bx["trail20"][:, S.FIRST:S.LAST + 1] <= S.END).all()


def test_buying_matches_the_a4_study():
    """A4's 2025 trades (22 Dec study), priced by this simulator."""
    sys.path.insert(0, R + "/pdh_pdl_2026-12-22")
    from a4_versions import sim, BASE, prepare
    old = [x for x in sim(prepare(), BASE) if x[0] < "2026"]
    assert len(old) > 100
    total = same = 0
    for day, net, _, _, _, typ, k, e, x, _, _ in old:
        z = D.bench.Day(day)
        o, _, _ = D.filled(z, z.s, k, 0 if typ == "CE" else 1)
        mine = float(S.net_buy(o[e], o[min(x, 374)]))
        total += mine; same += abs(mine - net) < 1
    print("A4 2025:", len(old), "trades, study", round(sum(x[1] for x in old)), "here", round(total), "identical", same)
    assert same / len(old) > .97
    assert total == pytest.approx(sum(x[1] for x in old), rel=.03)


def test_selling_matches_the_expiry_straddle_study():
    """E1's rule on 2025 with that study's entry (09:20's close), exit (15:10's close), costs and charges."""
    sys.path.insert(0, R + "/vol_scenarios_2026-12-21")
    from extract import charges as old_charges
    months = {}
    for x in [d for d in D.bench.ALL if d[:4] == "2025" and D.bench.EXP[d] == d]:
        z = D.bench.Day(x); i5 = np.nonzero(~np.isnan(z.C[5]).any(1))[0]
        row = {r["type"]: float(r["strike"]) for r in _atm_rows(x)}
        buy = sell = 0.0
        for sd, typ in enumerate(("CE", "PE")):
            _, h, c = D.filled(z, z.s, row[typ], sd)
            slip = lambda p: max(p * .005, .10)                                      # noqa: E731
            e = c[5]; sell += e - slip(e)
            hit = S.leg_stop(np.where(np.isnan(z.H[:, z.ki(row[typ]), sd]), 0, h), c, 6, e, 356)
            p = hit[1] if hit else c[355]
            buy += p + slip(p)
        months[x[:7]] = months.get(x[:7], 0) + (sell - buy) * 650 - old_charges(buy * 650, sell * 650, 4)
        assert len(i5)
    old = {}
    for line in open(R + "/vol_scenarios_2026-12-21/results_monthly_2025.txt"):
        a = [v.strip() for v in line.split("|")]
        if len(a) > 4 and a[0][:5] == "2025-":
            old[a[0]] = float(a[3].replace(",", ""))
    print({m: (round(v), round(old[m])) for m, v in months.items()})
    assert months.keys() == old.keys()
    for m, v in old.items():
        assert months[m] == pytest.approx(v, abs=max(1500, abs(v) * .03)), m


def _atm_rows(x):
    import csv, gzip
    with gzip.open(f"{D.bench.HIST}/{x}.csv.gz", "rt") as fh:
        return [r for r in csv.DictReader(fh) if int(r["offset"]) == 0 and (int(r["ts"]) + 19800) % 86400 // 60 == 560]


def test_replay_rules():
    d, t = [0, 0, 0, 0, 1], [10, 20, 60, 100, 5]
    x = [40, 50, 90, 130, 20]
    assert S.replay(d, t, [100.] * 5, x) == [0, 2, 4]                                # open until 40, pause to 55; 100 is inside the next pause
    assert S.replay(d, t, [-10_000., 1., 1., 1., 1.], x) == [0, 4]                   # day stop
    assert S.replay(d, t, [float("nan"), 1., 1., 1., 1.], x) == [1, 3, 4]


def _idea(signal, name):
    sets = [("test", tf, w) for tf in D.TFS for w in (1, 2)]
    m = types.SimpleNamespace(**{k: getattr(BB, k) for k in ("PARTNERS", "SELL", "SELL_PARTNERS", "DIRECTION", "SEEN_2026")})
    m.NAME, m.SETTINGS, m.BUY, m.signal = name, sets, ("test",), signal
    m.partners_for = lambda s: tuple(BB.PARTNERS)
    m.label = lambda s: f"{name} {s}"
    m.neighbours = lambda s: [n for n in sets if n != s and (n[1] == s[1] or n[2] == s[2])]
    return m


def test_a_rule_that_knows_the_future_is_found(P):
    """Signals at random times, right about the next hour 70% of the time."""
    def signal(st, k):
        g = np.random.default_rng(st[1] * 10 + st[2])
        n = 60 // st[1]; c = k["c"]
        ahead = np.sign(np.r_[c[n:], np.full(n, c[-1])] - c)
        right = np.where(g.random(len(c)) < .70, ahead, -ahead)
        return np.where(g.random(len(c)) < .04, right, 0).astype(int)
    r = F.find(_idea(signal, "planted"), shuffles=24, P=P, save=False)
    assert all(r["finalists"][0]["conditions"].values()), r["finalists"][0]["conditions"]


def test_random_signals_do_not_pass(P):
    fooled = 0
    for seed in range(5):
        def signal(st, k):
            g = np.random.default_rng([seed, st[1], st[2]])
            return np.where(g.random(len(k["c"])) < .04, g.choice([-1, 1], len(k["c"])), 0)
        r = F.find(_idea(signal, f"random {seed}"), shuffles=24, P=P, save=False)
        fooled += any(all(f["conditions"].values()) for f in r["finalists"])
    assert fooled <= 1


def test_2026_is_closed_to_the_search(monkeypatch):
    monkeypatch.delenv("FINDER_2026", raising=False)
    with pytest.raises(RuntimeError):
        F.load(*F.CHECK)


def _whole_path(signal, name, P, tmp_path, monkeypatch):
    monkeypatch.setattr(F, "HERE", str(tmp_path))                                    # its own finalists, results and log
    monkeypatch.setenv("FINDER_2026", "1"); monkeypatch.setenv("R_UNLOCK_2026", "1")
    idea = _idea(signal, name)
    F.find(idea, shuffles=60, P=P)
    return [x["verdict"] for x in F.check(idea)["finalists"]]


def test_the_whole_path_can_say_pass(P, tmp_path, monkeypatch):
    def signal(st, k):
        g = np.random.default_rng(st[1] * 10 + st[2])
        n = 60 // st[1]; c = k["c"]
        ahead = np.sign(np.r_[c[n:], np.full(n, c[-1])] - c)
        right = np.where(g.random(len(c)) < .70, ahead, -ahead)
        return np.where(g.random(len(c)) < .04, right, 0).astype(int)
    v = _whole_path(signal, "planted-path", P, tmp_path, monkeypatch)
    print(v)
    assert "PASS" in v


def test_the_whole_path_rejects_random_signals(P, tmp_path, monkeypatch):
    def signal(st, k):
        g = np.random.default_rng([77, st[1], st[2]])
        return np.where(g.random(len(k["c"])) < .04, g.choice([-1, 1], len(k["c"])), 0)
    v = _whole_path(signal, "random-path", P, tmp_path, monkeypatch)
    print(v)
    assert "PASS" not in v
