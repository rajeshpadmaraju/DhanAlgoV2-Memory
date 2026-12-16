"""
What if every trade of this week (14, 15, 16 Dec 2026) had had a +2% target and a -5% stop from the moment it was bought? Same buys, only the exits change.
Live ticks of our own recorder. Target: limit sell at buy x 1.02 (next 0.05 tick up), filled when the option TRADES 0.05 above it. Stop: first trade at or under
buy x 0.95, then a market sale: the price half a second later less half the usual bid/ask gap (0.12%). Neither by 15:10: sold then. Charges from the product.
"""
import sys, json, gzip, bisect, math, datetime as d, collections, pickle
B="/Users/rajesh/Developer/DhanAlgoBackendV2"; sys.path.insert(0,B)
from app.modules.strategies.charges import compute_charges
SP="/private/tmp/claude-501/s/054838970604/scratchpad/"; IST=d.timezone(d.timedelta(hours=5.5)); DAYS=("2026-12-14","2026-12-15","2026-12-16"); TK={}
def ticks(x):
    if x not in TK:
        o=collections.defaultdict(lambda:([],[]))
        for l in gzip.open(f"{B}/data/server/recordings/ticks-{x}.csv.gz","rt"):
            p=l.split(",")
            try: a=int(p[0])/1000; v=float(p[2])
            except (ValueError,IndexError): continue
            if v>0: o[p[1]][0].append(a); o[p[1]][1].append(v)
        TK[x]=o
    return TK[x]
def walk(x,sid,buy,t0,tg=.02,st=.05,through=.05,end="15:10:00"):
    """(exit price, exit time, 'target'|'stop'|'end', best % seen, worst % seen) from the fill on"""
    T,V=ticks(x)[str(sid)]; tp=math.ceil(round(buy*(1+tg)/.05,6))*.05 if tg else 1e9; sl=buy*(1-st) if st else -1; e=d.datetime.fromisoformat(f"{x}T{end}+05:30").timestamp(); i=bisect.bisect_right(T,t0); hi=lo=0.
    while i<len(T) and T[i]<e:
        v=V[i]; hi=max(hi,v/buy-1); lo=min(lo,v/buy-1)
        if v<=sl: j=min(bisect.bisect_left(T,T[i]+.5),len(T)-1); w=min(V[j],v) if V[j]<=sl else V[j]; return w*(1-.0012),T[i],"stop",hi,lo
        if v>=tp+through-1e-9: return tp,T[i],"target",hi,lo
        i+=1
    if i==0 or i>=len(T) and not T: return None
    return V[min(i,len(T)-1)]*(1-.0012),T[min(i,len(T)-1)],"end",hi,lo
def net(buy,sell,q): return (sell-buy)*q-compute_charges(buy*q,sell*q,2)["total"]
hm=lambda t:d.datetime.fromtimestamp(t,IST).strftime("%H:%M:%S")
def live():
    R=[]
    for x in DAYS:
        ev=[json.loads(l) for l in open(SP+f"week/events-{x}.jsonl")]; at={e["trade_id"]:e["ts"] for e in ev if e["event"]=="entered"}
        ps=json.load(open(SP+f"live/state-{x}.json"))["positions"]; ps=ps if isinstance(ps,list) else list(ps.values())
        for p in ps:
            if not p["bought_qty"]: continue
            q=p["bought_qty"]; b=p["bought_value"]/q; s=p["sold_value"]/p["sold_qty"]; t0=d.datetime.fromisoformat(at[p["trade_id"]]).timestamp(); r=walk(x,p["security_id"],b,t0)
            R.append(dict(day=x,id=p["trade_id"],what=p["label"][6:14],qty=q,buy=round(b,2),t_in=hm(t0),sold=round(s,2),t_out=p["closed_at"][11:19],why=p["exit_reason"],real=round(net(b,s,q)),real_gross=round((s-b)*q),x=round(r[0],2),x_t=hm(r[1]),x_why=r[2],new=round(net(b,r[0],q)),new_gross=round((r[0]-b)*q),best=r[3],worst=r[4]))
    return R
def paper():
    R=[]
    for l in open(SP+"live/trades.jsonl"):
        if not l.strip(): continue
        t=json.loads(l); x=t["entry_time"][:10]
        if x not in DAYS or t["strategy"]=="S6_IC_STRANGLE": continue
        t0=d.datetime.fromisoformat(t["entry_time"]).timestamp(); q=t["quantity"]; r=walk(x,t["security_id"],t["entry_price"],t0)
        R.append(dict(day=x,strategy=t["strategy"],t_in=t["entry_time"][11:19],what=f"{t['strike']:.0f} {t['option_type']}",qty=q,buy=t["entry_price"],real=round(t["net_pnl"]),new=round(net(t["entry_price"],r[0],q)) if r else None,x_why=r and r[2],x_t=r and hm(r[1]),x=r and round(r[0],2)))
    return R
if __name__=="__main__":
    L=live(); print("REAL TRADES (S8 live), after charges")
    for r in L: print(f"{r['day'][8:]} Dec {r['t_in']} {r['what']} {r['qty']:5d} buy {r['buy']:7.2f} | real: {r['sold']:7.2f} at {r['t_out']} {r['why']:20s} {r['real']:+8,} | +2/-5: {r['x']:7.2f} at {r['x_t']} {r['x_why']:6s} {r['new']:+8,} | until then best {r['best']:+.1%} worst {r['worst']:+.1%}")
    for x in DAYS: print(x,"real",f"{sum(r['real'] for r in L if r['day']==x):+,}","+2/-5",f"{sum(r['new'] for r in L if r['day']==x):+,}")
    print("TOTAL real",f"{sum(r['real'] for r in L):+,} (gross {sum(r['real_gross'] for r in L):+,})","| +2/-5",f"{sum(r['new'] for r in L):+,} (gross {sum(r['new_gross'] for r in L):+,})","targets",sum(r["x_why"]=="target" for r in L),"stops",sum(r["x_why"]=="stop" for r in L))
    print("same with 5 lots on every trade: real",f"{sum(net(r['buy'],r['sold'],325) for r in L):+,.0f}","| +2/-5",f"{sum(net(r['buy'],r['x'],325) for r in L):+,.0f}")
    P=paper(); print("\nPAPER, same buys, after charges"); tot=[0,0]
    for s in sorted({r["strategy"] for r in P}):
        v=[r for r in P if r["strategy"]==s]; a,b=sum(r["real"] for r in v),sum(r["new"] or 0 for r in v); print(f"{s:20s} {len(v):2d} trades | as it was {a:+8,} | +2/-5 {b:+8,} | targets {sum(r['x_why']=='target' for r in v)} stops {sum(r['x_why']=='stop' for r in v)} end {sum(r['x_why']=='end' for r in v)} | by day "+"  ".join(f"{x[8:]}: {sum(r['real'] for r in v if r['day']==x):+,} -> {sum(r['new'] or 0 for r in v if r['day']==x):+,}" for x in DAYS if any(r['day']==x for r in v)))
    u={}; [u.setdefault((r["day"],r["t_in"],r["what"]),r) for r in P]; U=list(u.values()); print("different trades (copies counted once):",len(U),"targets",sum(r["x_why"]=="target" for r in U),"stops",sum(r["x_why"]=="stop" for r in U),"end",sum(r["x_why"]=="end" for r in U))
    print("paper S8 trades:"); [print("  ",r["day"][8:],r["t_in"],r["what"],r["qty"],r["buy"],f"as it was {r['real']:+,} | {r['x_why']} {r['x']} at {r['x_t']} {r['new']:+,}") for r in P if r["strategy"]=="S8_ADAPTIVE"]
    pickle.dump((L,P),open(SP+"week/week.pkl","wb"))
