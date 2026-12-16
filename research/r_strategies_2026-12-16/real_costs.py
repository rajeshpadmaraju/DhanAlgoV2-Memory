"""
R1-R6, rules unchanged, with the bid/ask cost MEASURED on our own recordings (half spread 0.12-0.25% of the price, never under 0.05) instead of the 0.5% assumed.
Written 17 Dec 2026, AFTER the results at 0.5% were known: a corrected input, not a new test. 2025 is apart: the rules were chosen on it.
"""
from frozen import *; import bench
def run_all(x):
    ar=ar_(IX[x]) if IX[x]>=16 else None; return {r:run1(x,r,BASE[r],ar) for r in BASE}
if __name__=="__main__":
    T=[x for y in range(2022,2027) for x in days(y)]; res={}
    for c in (.005,.003,.002): bench.SLIP=c; res[c]=pmap(run_all,T)
    for r in BASE:
        print(f"== {r}")
        for c in res:
            v=[(q[r],x) for q,x in zip(res[c],T) if q[r] is not None]; o=[a for a,x in v if x[:4]!="2025"]; s=[a for a,x in v if x[:4]=="2025"]
            print(stats(o,f"  cost {c:.1%}, 2022-24 and 2026 (not chosen on)")); print("       by year "+" ".join(f"{y} {sum(a for a,x in v if x[:4]==y)/1000:+.0f}k ({sum(x[:4]==y for _,x in v)})" for y in ("2022","2023","2024","2025","2026"))+f" | months in profit {sum(g>0 for g in (lambda m:[sum(a for a,x in v if x[:7]==k) for k in m])(sorted({x[:7] for _,x in v if x[:4]!='2025'})))}/{len({x[:7] for _,x in v if x[:4]!='2025'})}")
    import pickle; pickle.dump((T,res),open(f"{B}/data/server/history/r_real_costs.pkl","wb"))
