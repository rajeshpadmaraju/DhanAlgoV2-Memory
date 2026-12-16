"""One day, trade by trade: paper log vs 1-minute history test; then the 9 recorded days with our OWN recording thinned to one check a minute (two phases)."""
import sys,io,contextlib; sys.path.insert(0, __file__.rsplit("/",1)[0])
with contextlib.redirect_stdout(io.StringIO()): import paper_match as pm
from paper_match import *
X="2026-12-15"; ids=OLD+NEW; cfg.DAY_STOP_LOSS_PER_LOT=1000.0
P=[p for p in paper(X) if p[0] in ids]; H=[conv(t) for t in run(X,ids)]
hm=lambda s:f"{s//3600:02d}:{s//60%60:02d}:{s%60:02d}"; f=lambda q:f"{hm(q[3])} {q[1]}{q[2]} {q[8]:.0f}L {q[4]:.2f}->{q[5]:.2f} {q[6][:22]} {q[7]:+.0f}"
for i in ids:
    p=[q for q in P if q[0]==i]; a=[q for q in H if q[0]==i]; used=set(); rows=[]
    for u in p:
        c=[j for j,q in enumerate(a) if j not in used and q[1:3]==u[1:3] and abs(q[3]-u[3])<=180]
        if c: j=min(c,key=lambda j:abs(a[j][3]-u[3])); used.add(j); rows.append((u[3],f(u),f(a[j])))
        else: rows.append((u[3],f(u),"-"))
    rows+=[(q[3],"-",f(q)) for j,q in enumerate(a) if j not in used]
    print(f"\n{i}: paper {len(p)} {sum(q[7] for q in p):+.0f} | backtest {len(a)} {sum(q[7] for q in a):+.0f}")
    for _,l,r in sorted(rows): print(f"  {l:66s} | {r}")
print("\nTOTAL paper",len(P),round(sum(q[7] for q in P)),"backtest",len(H),round(sum(q[7] for q in H)))
# data agreement at the same moment
h,_=load(X); r=lib.market(X)[0]; E=lambda s:d.datetime.fromisoformat(s.ts).timestamp(); ds=[];dp=[];do=[];dc=[]
for a in h:
    y=min(r,key=lambda s:abs(E(s)-E(a)))
    if abs(E(y)-E(a))>10: continue
    ds.append(abs(a.spot-y.spot)); dc.append(abs(a.pcr-y.pcr))
    for k in a.points:
        if k in y.points and abs(k-y.spot)<150:
            for s in("ce","pe"): q,w=getattr(a.points[k],s+"_ltp"),getattr(y.points[k],s+"_ltp"); dp.append(abs(q/w-1) if w else 0); q,w=getattr(a.points[k],s+"_oi"),getattr(y.points[k],s+"_oi"); do.append(abs(q/w-1) if w else 0)
print("data at the same moment (<10s apart):",len(ds),"moments | NIFTY diff median",round(st.median(ds),2),"| option price",f"{st.median(dp):.2%}","| OI",f"{st.median(do):.2%}","| PCR",round(st.median(dc),3))
D=["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]
I9=ids+["S12_SNAP_BACK"]; full={x:lib._md.get(x) or lib.market(x) for x in D}; res={}
res["as recorded (30s)"]={x:lib.run(x,I9,day_stop=1000) for x in D}
for ph in (0,1):
    for x in D: lib._md[x]=(full[x][0][ph::2],)+tuple(full[x][1:])
    res[f"own recording, one check a minute, phase {ph}"]={x:lib.run(x,I9,day_stop=1000) for x in D}
for x in D: lib._md[x]=full[x]
cfg.DAY_STOP_LOSS_PER_LOT=1000.0
res["1-minute history"]={x:run(x,I9) for x in D}
print("\n9 recorded days, net total / per trade"); base=res["as recorded (30s)"]
for n,z in res.items():
    T=[t for x in D for t in z[x]]; m=0;N_=0
    for x in D:
        for u in base[x]:
            N_+=1; m+=any(t.strategy==u.strategy and t.strike==u.strike and t.option_type==u.option_type and abs(d.datetime.fromisoformat(t.entry_time).timestamp()-d.datetime.fromisoformat(u.entry_time).timestamp())<=180 for t in z[x])
    print(f"{n:48s} n {len(T)} avg {st.mean(t.net_pnl for t in T):+.0f} total {sum(t.net_pnl for t in T):+,.0f} | same trades as recorded {m}/{N_}")
for i in I9: print(f"{i:20s} "+" | ".join(f"{sum(t.net_pnl for x in D for t in z[x] if t.strategy==i):+9.0f}/{sum(t.strategy==i for x in D for t in z[x]):2d}" for z in res.values()))
