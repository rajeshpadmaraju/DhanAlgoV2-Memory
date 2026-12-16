import pickle, json, statistics as st, collections
B="/Users/rajesh/Developer/DhanAlgoBackendV2"; Z=pickle.load(open(B+"/data/server/history/limits10.pkl","rb")); D=sorted({k[0] for k in Z}); SL=[None,.02,.03,.05,.07,.10,.15,.20]; TG=[None,.02,.03,.05,.07,.10,.15,.20,.30]
S=sorted({t[0] for v in Z.values() for t in v},key=lambda s:(0,int(''.join(c for c in s.split('_')[0] if c.isdigit())),s))
def tot(s,sl,tg,days=D): return sum(t[9] for x in days for t in Z[(x,sl,tg,None)] if t[0]==s)
def cnt(s,sl,tg,days=D): return sum(t[0]==s for x in days for t in Z[(x,sl,tg,None)])
f=lambda v:"-" if v is None else f"{v:.0%}"
if __name__=="__main__":
    W=collections.defaultdict(float)
    for l in open("/private/tmp/claude-501/s/054838970604/scratchpad/live/trades.jsonl"):
        if l.strip(): t=json.loads(l); W[(t["entry_time"][:10],t["strategy"])]+=t.get("net_pnl") or (t["realized_pnl"]-300)
    bad=[]; ok=0
    for (x,s),v in sorted(W.items()):
        if x in D and s in S:
            r=sum(t[9] for t in Z[(x,None,None,None)] if t[0]==s)
            if abs(r-v)<3: ok+=1
            else: bad.append((x[8:],s,round(v),round(r)))
    print("no limits against the server's own trades: same",ok,"different",len(bad),bad)
    print("\nTHE USER'S SETTING: stop 5%, target 10%, own exits kept (10 lots, after charges, 3-16 Dec)")
    for s in S:
        a,b=tot(s,None,None),tot(s,.05,.10); tr=[t for x in D for t in Z[(x,.05,.10,None)] if t[0]==s]; h=collections.Counter(t[10] for t in tr); print(f"{s:20s} as it is {a:+9,.0f} ({cnt(s,None,None):2d}) | 5/10 {b:+9,.0f} ({len(tr):2d}) diff {b-a:+9,.0f} | closed by stop {h['S']} target {h['T']} own exit {h['own']}")
    print("sum of all",round(sum(tot(s,None,None) for s in S)),round(sum(tot(s,.05,.10) for s in S)),"better in",sum(tot(s,.05,.10)>tot(s,None,None) for s in S),"of",len(S))
    print("\nALL STRATEGIES ADDED UP (thousand rupees): rows = stop, columns = target"); print("stop\\tgt "+"".join(f"{f(t):>8s}" for t in TG))
    for sl in SL: print(f"{f(sl):>8s} "+"".join(f"{sum(tot(s,sl,tg) for s in S)/1000:+8.0f}" for tg in TG))
    print("\nhow many of the",len(S),"strategies are better than as they are"); print("stop\\tgt "+"".join(f"{f(t):>8s}" for t in TG))
    for sl in SL: print(f"{f(sl):>8s} "+"".join(f"{sum(tot(s,sl,tg)>tot(s,None,None)+1 for s in S):8d}" for tg in TG))
    print("\nBEST pair per strategy over the 10 days, and what picking the best of the first 5 days gives in the last 5"); A,Bd=D[:5],D[5:]; g=[(sl,tg) for sl in SL for tg in TG]; s1=s2=0
    for s in S:
        b=max(g,key=lambda q:tot(s,*q)); a=max(g,key=lambda q:tot(s,*q,A)); n=tot(s,*a,Bd); o=tot(s,None,None,Bd); s1+=n; s2+=o
        print(f"{s:20s} best {f(b[0])}/{f(b[1])} {tot(s,*b):+9,.0f} (as it is {tot(s,None,None):+9,.0f}) | best of first 5 days {f(a[0])}/{f(a[1])}: last 5 days {n:+9,.0f} against {o:+9,.0f} as it is")
    print("last 5 days, all: chosen on the first 5",round(s1),"| as they are",round(s2))
