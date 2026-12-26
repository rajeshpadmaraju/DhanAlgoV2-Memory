"""2025 only: every AVWAP signal x anchor without a partner (all candle sizes and exits), and the best rule of each signal."""
import numpy as np
import finder as F, simulate as S
from ideas import avwap as AV

P = F.load(*F.FIND, AV); P.mid_key = AV.mid_key; P.skew_cut = F.skew_cut(P)
res = F.search(AV, P)
print("signal x anchor, no partner: versions (3 candle sizes x exits), profitable, trades, average trade, total, best t")
for s in AV.BUY + AV.SELL:
    for a in dict.fromkeys(x[2] for x in AV.SETTINGS if x[0] == s):
        v = [r for k, r in res.items() if k[0][0] == s and k[0][2] == a and not k[1]]
        n = sum(r[0] for r in v)
        print(f"  {s:15} {AV.ANCHOR_WORDS.get(a, a)!s:30} {len(v):3} {sum(r[1] > 0 for r in v):3} {n:6} {sum(r[1] for r in v) / max(n, 1):+8.0f} {sum(r[1] for r in v) / len(v):+11,.0f} {max(r[3] for r in v):+.2f}")
print("\nbest rule of each signal (40+ trades), by t")
for s in AV.BUY + AV.SELL:
    k = max((k for k, r in res.items() if k[0][0] == s and r[0] >= F.MIN_TRADES), key=lambda k: res[k][3])
    r = res[k]
    print(f"  {F.rule_name(AV, *k)}: {r[0]} trades, net {r[1]:+,.0f}, t {r[3]:.2f}")
ex = {}
for k, r in res.items():
    if r[0] >= F.MIN_TRADES and k[0][0] in AV.BUY:
        ex.setdefault(k[2], []).append(r)
print("\nbuying rules by exit (40+ trades): versions, profitable, average trade")
for e, v in ex.items():
    print(f"  {e:8} {len(v):5} {sum(r[1] > 0 for r in v):5} {np.mean([r[2] for r in v]):+8.0f}")
