"""Do replays reproduce the paper trades the server logged? Server reports (11, 14, 15 Dec; only strategies running today's rules that day)
vs (a) replay of our own recording, (b) the 1-minute history test. All P&L scaled to 10 lots (S8/S15/S16 expiry-morning trades: 5, as traded)."""
import sys; sys.path.insert(0, __file__.rsplit("/",1)[0]); sys.path.insert(0, __file__.rsplit("/",2)[0]+"/new_strategies_2026-12-15")
import re, statistics as st; from hist import *
from base import lib, load_recording, candles_from_snapshots as cfs
N="2026-12-15"; s,v=load_recording(lib.REC/f"snapshots-{N}.jsonl"); lib._md[N]=(s,cfs(s),v); lib.DAYS.append(N); lib.TICK_DAYS.append(N)
OLD=["S1_FADE","S1_FADE_V2","S1_FADE_V3","S1_FADE_V4","S1_FADE_V5","S8_ADAPTIVE"]; NEW=["S7_EXPIRY_SCALP","S9_OI_SURGE","S10_CANDLE_BREAK","S11_TWO_HOUR_TREND","S13_WRITER_FLOW","S14_SURGE_FLOW","S15_HYBRID","S16_HYBRID_GROWTH","S17_STEADY_WALL"]
STOP={"2026-12-11":1000,"2026-12-14":1500,"2026-12-15":1000}; num=lambda z:float(z.replace(",","").replace("+",""))
def paper(x):
    o=[]
    for l in open(f"{B}/data/server/reports/report-{x}.md").read().split("\n## Trades")[1].splitlines():
        c=[q.strip() for q in l.split("|")]
        if len(c)>12 and c[1].startswith("S") and c[1]!="Strategy" and ":" in c[2]:
            k,ty=c[3].split()[:2]; h,m,se=map(int,c[2].split(":")); o.append((c[1],k,ty,h*3600+m*60+se,num(c[6]),num(c[8]),c[9].split("·")[0].strip(),num(c[12]),num(c[4])))
    return o
def conv(t):
    e=d.datetime.fromisoformat(t.entry_time); ll=65
    return (t.strategy,f"{t.strike:.0f}",t.option_type.value,e.hour*3600+e.minute*60+e.second,t.entry_price,t.exit_price,t.exit_reason,t.net_pnl,t.quantity/ll)
tot={}
for x in STOP:
    ids=OLD+(NEW if x==N else []); P=[p for p in paper(x) if p[0] in ids]; cfg.DAY_STOP_LOSS_PER_LOT=float(STOP[x])
    H=[conv(t) for t in run(x,ids)]; O=[conv(t) for t in lib.run(x,ids,day_stop=STOP[x])]
    for nm,A in (("recording",O),("history",H)):
        for i in ids:
            p=[q for q in P if q[0]==i]; a=[q for q in A if q[0]==i]; used=set(); M=[]
            for u in p:
                c=[j for j,q in enumerate(a) if j not in used and q[1:3]==u[1:3] and abs(q[3]-u[3])<=180]
                if c: j=min(c,key=lambda j:abs(a[j][3]-u[3])); used.add(j); M.append((u,a[j]))
            tot.setdefault((nm,i),[]).append((x,len(p),len(a),sum(q[7] for q in p),sum(q[7] for q in a),M,[q for q in p if q not in [m[0] for m in M]],[q for j,q in enumerate(a) if j not in used]))
            if i=="S8_ADAPTIVE":
                print(x,nm); f=lambda q:f"{q[3]//3600:02d}:{q[3]//60%60:02d}:{q[3]%60:02d} {q[1]}{q[2]} {q[8]:.0f}L {q[4]:.2f}->{q[5]:.2f} {q[6]} {q[7]:+.0f}"
                for u,m in M: print("   BOTH ",f(u),"||",f(m))
                for q in tot[(nm,i)][-1][6]: print("   PAPER only",f(q))
                for q in tot[(nm,i)][-1][7]: print("   REPLAY only",f(q))
for nm in ("recording","history"):
    print("==",nm); G=[0]*5; AM=[]
    for i in OLD+NEW:
        r=tot[(nm,i)]; np,na,pp,pa=(sum(z[k] for z in r) for k in (1,2,3,4)); M=[m for z in r for m in z[5]]; AM+=M
        print(f"{i:20s} paper {np:3d} {pp:+9,.0f} | replay {na:3d} {pa:+9,.0f} | same {len(M)}/{np} | days "+" ".join(f"{z[3]/1000:+.1f}/{z[4]/1000:+.1f}" for z in r))
        for k,z in enumerate((np,na,pp,pa,len(M))): G[k]+=z
    print(f"ALL paper {G[0]} {G[2]:+,.0f} ({G[2]/G[0]:+.0f}/trade) replay {G[1]} {G[3]:+,.0f} ({G[3]/G[1]:+.0f}/trade) same {G[4]}")
    print("matched: paper avg",round(st.mean(m[0][7] for m in AM)),"replay avg",round(st.mean(m[1][7] for m in AM)),"| entry price diff",f"{st.mean(m[1][4]/m[0][4]-1 for m in AM):+.2%}","exit",f"{st.mean(m[1][5]/m[0][5]-1 for m in AM):+.2%}","| same exit reason",sum(m[0][6].split(' ')[0]==m[1][6] for m in AM),"/",len(AM))
