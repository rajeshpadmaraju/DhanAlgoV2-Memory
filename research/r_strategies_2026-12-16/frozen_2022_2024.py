"""
Second test of R1 and R3, rules UNCHANGED from frozen.py, on 2022-2024 (data nobody has looked at; this file was committed before the download began).
PASS MARK, all of: net > 0 and profit factor >= 1.25; at least 8 of 12 quarters positive; positive with double slippage; at least 70% of the neighbour settings positive; t-value >= 2.0.
R2, R4, R5, R6 already failed 2026; they are printed for information only and cannot pass here.
"""
from frozen import *
if __name__=="__main__":
    T=[x for y in (2022,2023,2024) for x in days(y)]; R=pmap(work,T); import pickle; pickle.dump((T,R),open(f"{B}/data/server/history/r_2022_2024.pkl","wb")); print(len(T),"days",T[0],T[-1])
    for r in BASE:
        g=lambda k:[(q[(r,k)],x) for q,x in zip(R,T) if q[(r,k)] is not None]
        v=g("base"); w=g("2x slip"); p=np.array([a for a,_ in v]); Q={}
        for a,x in v: Q.setdefault((x[:4],(int(x[5:7])+2)//3),[]).append(a)
        qp=sum(sum(a)>0 for a in Q.values()); m=np.mean([np.mean([a for a,_ in g(k)])>0 for k in NEAR[r]]); pf=p[p>0].sum()/-p[p<0].sum(); t=p.mean()/p.std(ddof=1)*len(p)**.5; w2=sum(a for a,_ in w)
        print(stats(p,r+(" TEST" if r in("R1","R3") else " info only"),[x for _,x in v])); print(f"    quarters positive {qp}/{len(Q)} | double slippage {w2/1000:+.0f}k | neighbours positive {m:.0%} | t {t:+.2f}")
        for y in ("2022","2023","2024"): print("   ",stats([a for a,x in v if x[:4]==y],y))
        if r in("R1","R3"): print("    PASS" if p.sum()>0 and pf>=1.25 and qp>=8 and w2>0 and m>=.7 and t>=2 else "    NOT PASSED")
