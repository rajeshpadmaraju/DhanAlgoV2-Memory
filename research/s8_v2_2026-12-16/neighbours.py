"""Settings around 'wall not -2% in 10 min + not late 15 points + 10-minute lockout', six clocks each; and the trade list of S8 vs the candidate."""
import s8v2; from s8v2 import *
C=dict(wall10=.02,chase=15,lock=10); N={"S8 as built":{}, "candidate":C}
for l in (3,5,7,15,20,30): N[f"lock {l}m"]={**C,"lock":l}
for w in (.01,.015,.025,.03): N[f"wall {w:.1%}"]={**C,"wall10":w}
for c in (10,20,25): N[f"late {c}"]={**C,"chase":c}
s8v2.V.clear(); s8v2.V.update(N); CL=(None,5,10,15,20,25)
if __name__=="__main__":
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: Z={(n,dl):r for n,dl,r in p.map(job,[(n,dl) for n in N for dl in CL])}
    tot=lambda r:sum(t[7] for x in D for t in r[x])
    print("clock:               paper     +5s     +10s     +15s     +20s     +25s |  average | trades | avg worst day | without the best day")
    for n in N:
        q=[tot(Z[(n,c)]) for c in CL]; wd=[min(sum(t[7] for t in Z[(n,c)][x]) for x in D) for c in CL]; bd=[max(sum(t[7] for t in Z[(n,c)][x]) for x in D) for c in CL]
        print(f"{n:16s}"+"".join(f"{v:+9,}" for v in q)+f" | {st.mean(q):+9,.0f} | {st.mean(sum(len(Z[(n,c)][x]) for x in D) for c in CL):.0f} | {st.mean(wd):+8,.0f} | {st.mean(a-b for a,b in zip(q,bd)):+8,.0f}")
    a,b=Z[("S8 as built",None)],Z[("candidate",None)]
    for x in D+[TODAY]:
        A={t[:3]:t for t in a[x]}; Bb={t[:3]:t for t in b[x]}
        print(x,"S8",sum(t[7] for t in a[x]),"candidate",sum(t[7] for t in b[x]),"| only S8:",[(k[0][:5],k[1],k[2],A[k][7]) for k in A if k not in Bb],"| only candidate:",[(k[0][:5],k[1],k[2],Bb[k][7]) for k in Bb if k not in A])
    df=[st.mean(sum(t[7] for t in Z[("candidate",c)][x])-sum(t[7] for t in Z[("S8 as built",c)][x]) for c in CL) for x in D]; print("average gain per day over six clocks",[round(v) for v in df],"mean",round(st.mean(df)),"se",round(st.stdev(df)/3))
