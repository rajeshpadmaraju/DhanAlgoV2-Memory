"""
Test bench for the R strategies: Dhan 1-minute NIFTY option history as arrays.
  day(x): Day with spot[375] (minute closes), K strikes, O/H/L/C/V/OI/IV [375, strikes, 2] (side 0 = CE, 1 = PE), NaN = no row.
  A signal may use minutes <= t and is filled at the OPEN of minute t+1 (no look-ahead).
  SLIP on every leg and side; charges from the product's config. Quantity 650 (10 lots of today).
2026 is locked: days(2026) raises unless R_UNLOCK_2026=1 is set (the one final test).
"""
import sys, os, glob, csv, gzip, json, datetime as d, numpy as np
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
B = "/Users/rajesh/Developer/DhanAlgoBackendV2"; sys.path.insert(0, B)
from app.modules.strategies import config as cfg
HIST = B + "/data/server/history/nifty_1m"; NPZ = B + "/data/server/history/npz"; os.makedirs(NPZ, exist_ok=True)
ALL = [x for x in (os.path.basename(f)[:10] for f in sorted(glob.glob(HIST + "/*.gz"))) if x not in ("2022-10-24", "2024-11-01", "2025-10-21")]   # evening-only festival sessions
MISSING = ["2022-02-08", "2023-01-23", "2024-01-11"]      # trading days whose download failed: in the calendar, not in the data
CAL = sorted(ALL + MISSING)
QTY = 650; SLIP = .005
def _expiries():
    out = {}; T = set(CAL)
    for x in ALL:
        e = d.date.fromisoformat(x)
        while True:
            if e.weekday() == (3 if e < d.date(2025, 9, 1) else 1):
                r = e
                while r.isoformat() not in T and x <= r.isoformat() <= ALL[-1]: r -= d.timedelta(days=1)
                if r.isoformat() >= x: out[x] = r.isoformat(); break
            e += d.timedelta(days=1)
    return out
EXP = _expiries()
def days(year):
    if year == 2026 and os.environ.get("R_UNLOCK_2026") != "1": raise RuntimeError("2026 is locked until the rules are frozen")
    return [x for x in ALL if x[:4] == str(year)]
def build(x):
    f = f"{NPZ}/{x}.npz"
    if os.path.exists(f): return
    rows = list(csv.DictReader(gzip.open(f"{HIST}/{x}.csv.gz", "rt")))
    K = sorted({float(r["strike"]) for r in rows}); ki = {k: i for i, k in enumerate(K)}
    A = np.full((7, 375, len(K), 2), np.nan); s = np.full(375, np.nan)
    for r in rows:
        m = ((int(r["ts"]) + 19800) % 86400) // 60 - 555
        if not 0 <= m < 375: continue
        A[:, m, ki[float(r["strike"])], int(r["type"] == "PE")] = [float(r[c] or "nan") for c in ("open", "high", "low", "close", "volume", "oi", "iv")]
        s[m] = float(r["spot"])
    np.savez_compressed(f, K=np.array(K), A=A.astype("f4"), s=s)
class Day:
    def __init__(self, x):
        z = np.load(f"{NPZ}/{x}.npz"); self.x = x; self.K = z["K"]; self.O, self.H, self.L, self.C, self.V, self.OI, self.IV = z["A"].astype("f8"); self.s = z["s"]
        s = self.s; i = np.where(~np.isnan(s))[0]; self.n = len(i)
        self.s = s[np.maximum.accumulate(np.where(np.isnan(s), 0, np.arange(375)))] if self.n else s
        if self.n: self.s[:i[0]] = s[i[0]]                                # 3 days start 2-4 minutes late
        self.exp = EXP[x]; self.dte = sum(x < y <= self.exp for y in CAL)      # trading days to expiry
        self.vol = np.nansum(self.V, axis=(1, 2)); c = np.cumsum(self.vol); self.vwap = np.cumsum(self.s * self.vol) / np.maximum(c, 1)
    def ki(self, k):
        i = np.searchsorted(self.K, k); return int(i) if i < len(self.K) and self.K[i] == k else None
    def atm(self, t): return round(self.s[t] / 50) * 50
    def px(self, arr, t, k, side):
        """price at minute t, walking back up to 10 minutes over missing rows"""
        i = self.ki(k)
        if i is None: return np.nan
        for q in range(t, max(t - 10, -1), -1):
            v = arr[q, i, side] if q == t else self.C[q, i, side]
            if not np.isnan(v): return v
        return np.nan
@lru_cache(maxsize=600)
def day(x): return Day(x)
def charges(buy, sell, orders):
    to = buy + sell; br = cfg.BROKERAGE_PER_ORDER * orders; ex = to * (cfg.EXCHANGE_TXN_PCT + cfg.IPFT_PCT); se = to * cfg.SEBI_FEE_PCT
    return br + sell * cfg.STT_SELL_PCT + ex + se + buy * cfg.STAMP_DUTY_BUY_PCT + (br + ex + se) * cfg.GST_PCT
def slip(p, sign): return max(.05, p + sign * max(.05, p * SLIP))
def stats(p, label="", dates=None):
    p = np.array(p, float)
    if len(p) < 2: return f"{label:44s} n {len(p)}"
    eq = np.cumsum(p); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max(); g, l = p[p > 0].sum(), -p[p < 0].sum(); q = ""
    if dates is not None:
        b = {}
        for x, v in zip(dates, p): b.setdefault(x[:4] + "Q" + str((int(x[5:7]) + 2) // 3), []).append(v)
        q = " | " + " ".join(f"{sum(v)/1000:+.0f}k" for _, v in sorted(b.items()))
    return f"{label:44s} n {len(p):4d} won {np.mean(p>0):3.0%} avg {p.mean():+6.0f} tot {p.sum()/1000:+6.0f}k pf {g/max(l,1):.2f} t {p.mean()/p.std(ddof=1)*len(p)**.5:+.1f} dd {dd/1000:.0f}k worst {p.min()/1000:.0f}k{q}"
def pmap(f, xs):
    import multiprocessing as mp
    with ProcessPoolExecutor(12, mp_context=mp.get_context("fork")) as p: return list(p.map(f, xs, chunksize=4))
if __name__ == "__main__": pmap(build, ALL); print(len(ALL), "days built")
