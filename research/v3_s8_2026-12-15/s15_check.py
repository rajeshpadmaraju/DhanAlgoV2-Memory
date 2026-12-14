"""S15 as built, through the engine, against the simulated hybrid (S8 picks, V3 exits) it was specified from."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from harness import *
S15 = "S15_HYBRID"
sim = run(gate="full", s8_mode="momentum", joint_stop=True, shared_slot=True)
real = {d: [t for t in lib.run(d, [S15], day_stop=1000) if t.strategy == S15] for d in D}
line("simulated hybrid", as_per(sim)); line("S15 as built", as_per(real))
def k(t): return (t.entry_time, t.strike, t.option_type.value, t.lots, t.entry_price, t.exit_time, t.exit_price, t.exit_reason, round(t.net_pnl, 2))
same = all([k(t) for t in sim[d]] == [k(t) for t in real[d]] for d in D)
print("trade for trade identical:", same)
if not same:
    for d in D:
        a, b_ = [k(t) for t in sim[d]], [k(t) for t in real[d]]
        if a != b_:
            print(d); [print("   sim ", x) for x in a if x not in b_]; [print("   S15 ", x) for x in b_ if x not in a]
for d in D:
    for t in real[d][:1]: print(d[5:], t.signal_type, "|", " || ".join(t.notes)[:420])
