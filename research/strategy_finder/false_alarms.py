"""How often does a worthless idea (signals at random times, random side) meet every 2025 condition? 2025 only."""
import contextlib, io, sys
import numpy as np
import finder as F, simulate as S
from test_finder import _idea

N, SH = int(sys.argv[1]) if len(sys.argv) > 1 else 100, 100
P = F.load(*F.FIND); F.price(P, S.SLIP)
hit, no_luck, partners = 0, 0, {}
for seed in range(1000, 1000 + N):
    def signal(st, k):
        g = np.random.default_rng([seed, st[1], st[2]])
        return np.where(g.random(len(k["c"])) < .04, g.choice([-1, 1], len(k["c"])), 0)
    with contextlib.redirect_stdout(io.StringIO()):
        r = F.find(_idea(signal, str(seed)), shuffles=SH, P=P, save=False)
    ok = [f for f in r["finalists"] if all(f["conditions"].values())]
    hit += bool(ok)
    no_luck += r["met_all"] > 0
    for f in ok:
        for p in f["partners"]:
            partners[p] = partners.get(p, 0) + 1
print(f"{N} random ideas: {no_luck} have a rule that meets the 2025 conditions without the luck check, {hit} also with it ({hit / N:.0%})")
print("partners in those that got through:", partners)
