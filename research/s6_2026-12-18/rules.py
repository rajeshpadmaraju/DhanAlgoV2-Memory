import sys,os; HERE="/private/tmp/claude-501/s/521206399689/scratchpad/s6"; sys.path.insert(0,HERE)
src=open(HERE+"/ivfix.py").read().split('if __name__=="__main__":')[0].replace("print(x,","(lambda *a:None)(x,").replace('print("used"','(lambda *a:None)("used"')
exec(src)
hist.HIST=B+"/data/server/history/nifty_1m"; hist.CACHE=B+"/data/server/history/cache"; hist.DAYS.remove("2026-12-16"); DY=hist.DAYS
V2={}
for f in("vix_2025.json","vix_2026.json"):
    for t,c in json.load(open(HERE+"/"+f)): V2.setdefault(d.datetime.fromtimestamp(t,IST).date().isoformat(),[]).append((to_chart_epoch(t)+60,c))
X=[x for x in DY if x[:4] in("2025","2026")]
cfg.SL_DEBIT_MULTIPLIER=2.0; A=y26.pmap(y26.go,[(x,V2.get(x,[]),[(.5,.0025)]) for x in X])
cfg.SL_DEBIT_MULTIPLIER=.5; C=y26.pmap(y26.go,[(x,V2.get(x,[]),[(.15,.0025),(.5,.0025)]) for x in X])
pick=lambda R,k,first:[r for _,i,o in R if o for r in (o[k][0][:1] if first else o[k][0])]
S={"S6":pick(A,(.5,.0025),False),"V2 (15% target, 50% stop, 1/day)":pick(C,(.15,.0025),True),"S6 + 50% stop only, 1/day":pick(C,(.5,.0025),True)}
def gap(x):
    i=DY.index(x); return abs(load(x)[0][0].spot/load(DY[i-1])[0][-1].spot-1)*100
days={r['day'] for v in S.values() for r in v}; G={x:gap(x) for x in days}
RBI={"2025-02-07","2025-04-09","2025-06-06","2025-08-06","2025-10-01","2025-12-05","2026-02-06","2026-04-08","2026-06-05","2026-08-05","2026-10-07","2026-12-04"}; BUD={"2025-02-01","2026-02-01"}
def line(n,T):
    f=lambda y:sum(r['net'] for r in T if r['day'][:4]==y); b=[r for r in T if r['net']<-20000]
    print(f"  {n:42s} n {len(T):3d} 2025 {f('2025'):+9,.0f} 2026 {f('2026'):+9,.0f} both {f('2025')+f('2026'):+9,.0f} | big losses {len(b)} worst {min(r['net'] for r in T):,.0f}")
for n,T in S.items():
    print("\n"+n); line("all",T)
    for g in(.4,.5,.6,.7,.8,1.0): line(f"skip gap over {g}%",[r for r in T if G[r['day']]<=g])
    line("skip Budget + RBI days",[r for r in T if r['day'] not in RBI|BUD]); line("skip gap over 0.5% + Budget + RBI",[r for r in T if G[r['day']]<=.5 and r['day'] not in RBI|BUD])
    print("   RBI/Budget days:",[(r['day'],r['e'],round(r['net'])) for r in T if r['day'] in RBI|BUD])
    print("   big:",[(r['day'],round(r['net']),r['why'],round(G[r['day']],2)) for r in sorted(T,key=lambda r:r['net'])[:9]])
rng=np.random.default_rng(1); T=S["S6"]; p=np.array([r['net'] for r in T]); g=np.array([G[r['day']] for r in T]); k=(g>.5).sum(); real=p[g>.5].sum(); print("\ngap>0.5 S6: n",k,"net",round(real),"chance a random",k,"trades do as badly",np.mean([p[rng.permutation(len(p))[:k]].sum()<=real for _ in range(20000)]))
D2={}
for f in("run",):
    import importlib; m=importlib.import_module("run"); prev=None
    for x in m.DAYS:
        s=m.rp.load_recording(m.path(x))[0]
        if prev and s[0].ts[11:16]<"09:20": D2[x]=round((s[0].spot/prev-1)*100,2)
        prev=s[-1].spot
print("December recorded gaps %",D2)
