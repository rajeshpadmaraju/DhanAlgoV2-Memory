"""S6 (real engine code) on Dhan 1-minute history, 2025. Strikes outside the ATM+-10 data window are priced by extending the log price."""
import os; os.environ["TZ"]="Asia/Kolkata"
import sys,json,math,asyncio,pickle,datetime as d
from dataclasses import replace
M="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/history"; sys.path.insert(0,M)
os.chdir("/Users/rajesh/Developer/DhanAlgoBackendV2")
import hist; from hist import *
from app.modules.strategies import replay as rp
from app.modules.strategies.s6_ic_strangle import strike_selector as ss, credit_calculator as cc
HERE=os.path.dirname(os.path.abspath(__file__))
def vix25():
    o={}
    for t,c in json.load(open(HERE+"/vix_2025.json")):
        e=to_chart_epoch(t); o.setdefault(d.datetime.fromtimestamp(t,IST).date().isoformat(),[]).append((e+60,c))
    return o
def bs(S,K,v,t,call):
    c=S*ss.bs_delta_call(S,K,v,t)-K*math.exp(-cfg.RISK_FREE_RATE*t)*ss._norm_cdf((math.log(S/K)+(cfg.RISK_FREE_RATE-.5*v*v)*t)/(v*math.sqrt(t)))
    return c if call else c-S+K*math.exp(-cfg.RISK_FREE_RATE*t)
def iv(S,K,p,t,call):
    a,b=.01,2.
    for _ in range(30):
        m=(a+b)/2
        if bs(S,K,m,t,call)>p: b=m
        else: a=m
    return a*100
def fillin(s):
    P=s.points; ks=sorted(P); S=s.spot
    if len(ks)<6: return s
    t=ss.time_to_expiry_years(d.datetime.fromisoformat(s.ts),s.expiry); new=dict(P)
    def px(k,call):
        g=lambda x:(P[x].ce_ltp if call else P[x].pe_ltp)
        if ks[0]<k<ks[-1]:
            a=max(x for x in ks if x<k); b=min(x for x in ks if x>k); return math.exp(math.log(max(g(a),.05))+(math.log(max(g(b),.05))-math.log(max(g(a),.05)))*(k-a)/(b-a))
        if (call and k>ks[-1]) or (not call and k<ks[0]):
            a,b=(ks[-1],ks[-3]) if call else (ks[0],ks[2]); pa,pb=max(g(a),.05),max(g(b),.05)
            return max(.05,min(pa,pa*math.exp(-(math.log(pb)-math.log(pa))/abs(a-b)*abs(k-a))))
        return None
    c=round(S/50)*50
    for k in range(int(c-1000),int(c+1001),50):
        k=float(k)
        if k in P: continue
        ce,pe=px(k,True),px(k,False)
        if ce is None: ce=max(0,S-k)+(pe or .05)
        if pe is None: pe=max(0,k-S)+(ce or .05)
        h=lambda p:max(.05,p*HALF)
        new[k]=StrikePoint(strike=k,ce_oi=0,pe_oi=0,ce_chg=0,pe_chg=0,ce_vol=0,pe_vol=0,ce_ltp=round(ce,2),pe_ltp=round(pe,2),ce_ask=round(ce+h(ce),2),pe_ask=round(pe+h(pe),2),ce_bid=round(max(.05,ce-h(ce)),2),pe_bid=round(max(.05,pe-h(pe)),2),
            ce_iv=iv(S,k,ce,t,True) if k>S else 15,pe_iv=iv(S,k,pe,t,False) if k<S else 15,ce_sid=f"{k:.0f}CE",pe_sid=f"{k:.0f}PE")
    for k,p in list(new.items()):      # rows whose IV is missing
        if k>S and not p.ce_iv: new[k]=replace(p,ce_iv=iv(S,k,p.ce_ltp,t,True)) if hasattr(p,"__dataclass_fields__") else p.model_copy(update=dict(ce_iv=iv(S,k,p.ce_ltp,t,True)))
        if k<S and not p.pe_iv: new[k]=replace(new[k],pe_iv=iv(S,k,p.pe_ltp,t,False)) if hasattr(p,"__dataclass_fields__") else new[k].model_copy(update=dict(pe_iv=iv(S,k,p.pe_ltp,t,False)))
    s.points=new; return s
def go(a):
    day,vx,cfgs=a; snaps,_=load(day); cut="14:32"
    snaps=[fillin(s) for s in snaps if s.ts[11:16]>="09:40" and s.ts[11:16]<=cut]; out={}
    if not snaps or not vx: return day,None,None
    at10=next((s for s in snaps if s.ts[11:16]>="10:00"),snaps[0]); info=dict(dte=(d.date.fromisoformat(snaps[0].expiry)-d.date.fromisoformat(day)).days,vix=next((v for e,v in vx if e>=at10.epoch),vx[-1][1]),mv=snaps[-1].spot-at10.spot,exp=snaps[0].expiry)
    for tg,sl in cfgs:
        cfg.PROFIT_TARGET_PCT=tg; cfg.SLIPPAGE_PCT_S6_SHORT=cfg.SLIPPAGE_PCT_S6_LONG=sl
        st=InMemoryStrategyStore(); e=ReplayEngine(st,[],vx,["S6_IC_STRANGLE"]); e.context=MarketContext(); e.context.days={}
        async def f():
            for s in snaps: await e.process_snapshot(s,d.datetime.fromisoformat(s.ts))
        asyncio.run(f()); res=[]
        for t in sorted(st.closed,key=lambda t:t.entry_time):
            w=[x for x in snaps if t.entry_time<=x.ts<=t.exit_time]; pts=[]
            for x in w:
                c=x.points[t.short_ce_strike].ce_ltp+x.points[t.short_pe_strike].pe_ltp if t.short_ce_strike in x.points and t.short_pe_strike in x.points else None
                if c is not None and t.regime=="strangle": pts.append((t.entry_price-c)*650)
            res.append(dict(day=day,e=t.entry_time[11:16],x=t.exit_time[11:16],reg=t.regime,ce=t.short_ce_strike,pe=t.short_pe_strike,cr=t.entry_price,xp=t.exit_price,why=t.exit_reason,net=t.net_pnl,s0=t.spot_at_entry,s1=w[-1].spot,worst=min(pts) if pts else None,vix=t.vix_at_entry,**{k:info[k] for k in("dte","exp")}))
        rej={}
        for g in st.signals:
            if g.state=="rejected":
                r=g.reason.split("=")[0] if "credit" in g.reason else ("vix>=18" if "too high" in g.reason else "slope" if "expanding" in g.reason else "trend" if "trend" in g.reason else "lowvix" if "No suitable" in g.reason else g.reason[:22]); rej[r]=rej.get(r,0)+1
        out[(tg,sl)]=(res,len(e.open_trades),rej)
    return day,info,out
def pmap(f,xs):
    import multiprocessing as mp
    with mp.get_context("fork").Pool(max(2,(os.cpu_count() or 4)-2)) as p: return p.map(f,xs,chunksize=2)
if __name__=="__main__":
    import time; t0=time.time()
    dec=[]
    for x in ["2026-12-%02d"%i for i in(2,3,4,9,10,11)]:
        f=f"data/server/recordings/snapshots-{x}.jsonl"; f=f if os.path.exists(f) else f"data/recordings/snapshots-{x}.jsonl"; dec.append((x,rp.load_recording(rp.Path(f))[1],[(.5,.015)]))
    print("CHECK December, history method:")
    for x,i,o in pmap(go,dec): print(x,[(r["e"],r["ce"],r["pe"],r["cr"],r["xp"],r["why"],round(r["net"])) for r in o[(.5,.015)][0]] if o else None)
    V=vix25(); C=[(tg,sl) for sl in(.015,.0025) for tg in(.5,.10,.15)]; Y=[x for x in DAYS if x[:4]=="2025"]; print(len(Y),"days, VIX missing on",[x for x in Y if x not in V])
    R=pmap(go,[(x,V.get(x,[]),C) for x in Y]); pickle.dump(R,open(HERE+"/y25.pkl","wb")); print("secs",round(time.time()-t0))
