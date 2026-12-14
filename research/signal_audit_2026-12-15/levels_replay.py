"""The levels that looked best in levels.py, replayed as entry rules (a skipped trade frees the slot for the next)."""
import sys, io, contextlib; sys.path.insert(0, __file__.rsplit("/", 1)[0])
with contextlib.redirect_stdout(io.StringIO()): import gate
from gate import *
FLAGS.update({
    "rise<1%": lambda f: f["wall_d2_pct"] < 1.0, "rise<0.5%": lambda f: f["wall_d2_pct"] < 0.5, "rise<1.5%": lambda f: f["wall_d2_pct"] < 1.5, "rise<2%": lambda f: f["wall_d2_pct"] < 2.0,
    "not 2 ups ahead": lambda f: f["ups"] - f["downs"] < 2, "10min fell 2%+": lambda f: (f["wall_d10_pct"] if f["wall_d10_pct"] is not None else 0) < -2,
    "nearer than 45": lambda f: f["dist"] < 45, "nearer than 60": lambda f: f["dist"] < 60,
})
RULES = [("support rose 1%+ in 2 min", ["rise<1%"], 1), ("support rose 0.5%+ in 2 min", ["rise<0.5%"], 1), ("support rose 1.5%+ in 2 min", ["rise<1.5%"], 1), ("support rose 2%+ in 2 min", ["rise<2%"], 1),
         ("2 or more ups ahead", ["not 2 ups ahead"], 1), ("not after a 2%+ fall in 10 min", ["10min fell 2%+"], 1), ("support 45+ points away", ["nearer than 45"], 1), ("support 60+ points away", ["nearer than 60"], 1),
         ("rose 1%+ AND 45+ away", ["rise<1%", "nearer than 45"], 1), ("rose 1%+ AND no 2% fall in 10 min", ["rise<1%", "10min fell 2%+"], 1), ("rose 1%+ AND 2 ups ahead", ["rise<1%", "not 2 ups ahead"], 1)]
for sid in (S8, "S15_HYBRID", V2, "S1_FADE_V3"):
    print(); row(f"{sid} as built", run(sid))
    for label, use, lim in RULES: row(f"  only when: {label}", run(sid, use, lim))
