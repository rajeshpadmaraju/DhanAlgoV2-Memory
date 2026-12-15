import sys,pickle,statistics as st,bisect; sys.path.insert(0, __file__.rsplit("/",1)[0])
from hist import *
R=pickle.load(open(CACHE+"/../retest.pkl","rb")); U=[x for x in DAYS if x<"2026-12"]
M={}
for x in DAYS:
    s=load(x)[0][1::2]; a=b_=0
    for p,q in zip(s,s[1:]):
        for k in q.points:
            if k in p.points and abs(k-q.spot)<200: a+=1; b_+=p.points[k].pe_oi!=q.points[k].pe_oi
    M.setdefault(x[:7],[]).append(b_/a)
print("share of minutes in which a strike's OI changed:"," ".join(f"{k[2:]} {st.mean(v):.0%}" for k,v in M.items()))
hi={k for k,v in M.items() if st.mean(v)>.9}
def T(s,f=lambda x,t:True,days=U): return [(x,t) for x in days for t in R[x][0] if t["s"]==s and f(x,t)]
def line(n,v): 
    if v: print(f"  {n:34s} n {len(v):4d} won {sum(a>0 for a in v)/len(v):4.0%} avg {sum(v)/len(v):+7.0f} total {sum(v):+11,.0f} t {st.mean(v)/st.stdev(v)*len(v)**.5:+.1f}")
print("FADES, months with slow OI vs fast OI")
for s in ("S1_FADE_V2","S1_FADE_V4","S8_ADAPTIVE","S15_HYBRID","S16_HYBRID_GROWTH","S17_STEADY_WALL"):
    for n,g in (("slow OI",lambda x:x[:7] not in hi),("fast OI",lambda x:x[:7] in hi)): line(s+" fades "+n,[t["net"] for x,t in T(s,lambda x,t:"MOMO" not in t["sig"] and g(x))])
print("BREAKOUTS, buying later and worse than the signal price (650 units; S8 part at 325)")
for s in ("S7_EXPIRY_SCALP","S10_CANDLE_BREAK"):
    V={k:[] for k in ("as built","next minute average","next minute worst","as built +1%","as built +2%","as built +3%")}; Q={}
    for x,t in T(s):
        _,bars=load(x); sid=f"{t['k']:.0f}{t['ot']}"; e=d.datetime.fromisoformat(t["e"]).timestamp(); v=bars[sid]; i=bisect.bisect_right(v,(e+.5,))-1
        bar=next((b for b in v[max(i,0):i+2] if b[0]<=e<b[0]+60),None)
        V["as built"].append(t["net"]); q=x[:4]+"Q"+str((int(x[5:7])-1)//3+1)
        if bar:
            u=t["lots"]*65; av=sum(bar[1:])/4
            V["next minute average"].append(t["net"]-(av*1.005-t["ep"])*u); V["next minute worst"].append(t["net"]-(bar[2]-t["ep"])*u); Q.setdefault(q,[]).append(t["net"]-(av*1.005-t["ep"])*u)
        for p in (1,2,3): V[f"as built +{p}%"].append(t["net"]-t["ep"]*p/100*t["lots"]*65)
    print(s,"avg price",round(st.mean(t["ep"] for _,t in T(s))),"top 5% of trades make",f"{sum(sorted(V['as built'])[-len(V['as built'])//20:]):+,.0f}")
    for k,v in V.items(): line(k,v)
    print("   quarters at the realistic 'next minute average':"," ".join(f"{k} {sum(v):+,.0f}" for k,v in Q.items()))
    line("CE",[t["net"] for x,t in T(s,lambda x,t:t["ot"]=="CE")]); line("PE",[t["net"] for x,t in T(s,lambda x,t:t["ot"]=="PE")])
