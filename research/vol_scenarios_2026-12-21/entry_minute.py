"""Expiry-day short straddle, 25% stop per leg (filled at the next minute's close), exit 15:10: entry at the END of each
minute 09:15..09:30 (the bar 09:19 ends at 09:20:00, the bar 09:20 at 09:21:00). 650 qty, charges, 0.5%/10 paise slippage."""
import statistics as st
from concurrent.futures import ProcessPoolExecutor
from robust import load, EXPD, QTY, charges, EOD
def sim(x):
    book, atm, spot = load(x); out = {}
    def bar(key, m):
        b = book.get(key, {})
        while m >= 555 and m not in b: m -= 1
        return b.get(m)
    for t in range(555, 571):
        if t not in atm: continue
        K = atm[t]; buy = sell = 0.0; ok = True
        for typ in ("CE", "PE"):
            key = (typ, K); e = bar(key, t)
            if not e: ok = False; break
            entry = e[3]; slip = lambda p: max(p * .005, .10); sell += entry - slip(entry); px = None
            for m in range(t + 1, EOD + 1):
                b = book[key].get(m)
                if b and b[1] >= entry * 1.25: px = (bar(key, m + 1) or b)[3]; break
            if px is None: px = bar(key, EOD)[3]
            buy += px + slip(px)
        if ok: out[t] = (sell - buy) * QTY - charges(buy * QTY, sell * QTY, 4)
    return x, out
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p: R = dict(p.map(sim, EXPD, chunksize=4))
    print("entry at  | 2022-24 ₹/day  won | 2025-26 ₹/day  won | all 5 years: ₹/day, t, total")
    for t in range(555, 571):
        a = [o[t] for x, o in R.items() if x < "2025" and t in o]; b = [o[t] for x, o in R.items() if x >= "2025" and t in o]; v = a + b
        m = st.mean(v); tt = m / (st.pstdev(v) / len(v) ** .5)
        print(f"{(t+1)//60:02d}:{(t+1)%60:02d}:00  | {st.mean(a):+8,.0f} {sum(q>0 for q in a)/len(a):5.0%} | {st.mean(b):+8,.0f} {sum(q>0 for q in b)/len(b):5.0%} | {m:+7,.0f}  t {tt:+4.1f}  {sum(v):+11,.0f}")
