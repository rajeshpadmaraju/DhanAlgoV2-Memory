"""Independent of the engine: every S12 trade against the raw tick files; and the yardstick (unit) per day with the two sets of previous days."""
import gzip, pickle, sys, datetime as dt
B="/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/"; out=pickle.load(open(B+"history/s12_recorded.pkl","rb"))
ep=lambda z:dt.datetime.fromisoformat(z).timestamp()
best3=sorted((t.net_pnl for v in out.values() for t in v),reverse=True)[:3]; print("three best trades",[round(x) for x in best3],"sum",round(sum(best3)))
for x,T in out.items():
    if not T: continue
    need={str(t.security_id) for t in T}; q={s:[] for s in need}
    with gzip.open(B+f"research_recordings/ticks-{x}.csv.gz" if x<"2026-12-16" else B+f"recordings/ticks-{x}.csv.gz","rt") as f:
        for l in f:
            p=l.split(",")
            if p[1] in q:
                try: q[p[1]].append((int(p[0])/1000,float(p[2])))
                except ValueError: pass
    for t in T:
        v=q[str(t.security_id)]; a,b=ep(t.entry_time),ep(t.exit_time); near=lambda z,w=20:[p for s,p in v if abs(s-z)<=w]; inn=[p for s,p in v if a<=s<=b]
        n1,n2=near(a),near(b)
        print(f"{x} {t.entry_time[11:19]} {t.strike:.0f}{t.option_type.value} buy {t.entry_price:.2f} ticks then {min(n1):.2f}-{max(n1):.2f} | sell {t.exit_price:.2f} ticks then {min(n2):.2f}-{max(n2):.2f} | during: low {min(inn):.2f} ({min(inn)/t.entry_price-1:+.1%}) high {max(inn):.2f} ({max(inn)/t.entry_price-1:+.1%}) | stop {t.sl_premium:.2f}")
