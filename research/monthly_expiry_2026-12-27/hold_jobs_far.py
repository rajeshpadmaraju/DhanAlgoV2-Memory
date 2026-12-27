"""Extra calls: for every early exit whose strike was more than 500 points away, the out-of-the-money side at 7 and 4 steps as well (to follow the
real price curve to the strike); and 10 days inside the last week, where the monthly contract is also in our nearest-expiry history (cross-check)."""
import json, os
os.environ["R_UNLOCK_2026"] = "1"
import hold_jobs as J
P = json.load(open("hold_jobs.json")); calls = P["calls"]; seen = {tuple(c) for c in calls}; n = len(calls)
def add(c):
    if tuple(c) not in seen: seen.add(tuple(c)); calls.append(c)
for p in P["plan"]:
    for m in p["marks"].values():
        l = m["CE"]
        if l["edge"]:
            s = 1 if l["off"] > 0 else -1
            for o in (7, 4): add([l["day"], l["code"], "CALL" if s > 0 else "PUT", s * o])
P["check"] = [[J.CAL[J.CAL.index(e) - 2], 1, ot, 0] for e in J.exps[3::12] for ot in ("CALL", "PUT")]
for c in P["check"]: add(c)
json.dump(P, open("hold_jobs.json", "w")); print("added", len(calls) - n, "calls; cross-check days", sorted({c[0] for c in P["check"]}))
