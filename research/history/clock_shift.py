"""Would paper itself repeat? Our own recording + live ticks, with the server's 30s check moved by a few seconds (same engine, same OI, prices from the ticks at the new moment).
Also: how close are the 1-minute history's prices to our ticks, at the minute's end and half a minute later."""
import sys,io,contextlib; sys.path.insert(0, __file__.rsplit("/",1)[0])
with contextlib.redirect_stdout(io.StringIO()): import paper_match as pm
from paper_match import *; import dataclasses as dc
D=["2026-12-03","2026-12-04","2026-12-07","2026-12-08","2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]; I9=OLD+NEW+["S12_SNAP_BACK"]
full={x:lib.market(x) for x in D}; E=lambda s:d.datetime.fromisoformat(s.ts).timestamp()
def at(tk,sid,t,age=60):
    a=tk.get(str(sid)); 
    if not a: return None
    i=bisect.bisect_right(a[0],t)-1
    return a[1][i] if i>=0 and t-a[0][i]<=age else None
cov=[0,0]
def shift(x,dl):
    tk=lib.load_ticks(x); o=[]
    for s in full[x][0]:
        t=E(s)+dl; pts={}
        for k,p in s.points.items():
            ch={}
            for side in("ce","pe"):
                old=getattr(p,side+"_ltp"); new=at(tk,getattr(p,side+"_sid"),t)
                if abs(k-s.spot)<200: cov[0]+=1; cov[1]+=new is not None
                if new and old:
                    ch[side+"_ltp"]=new
                    for z in("_bid","_ask"):
                        v=getattr(p,side+z)
                        if v: ch[side+z]=round(max(.05,v+new-old),2)
            pts[k]=dc.replace(p,**ch) if ch else p
        sp=at(tk,"13",t) or s.spot
        o.append(dc.replace(s,ts=d.datetime.fromtimestamp(t,IST).isoformat(),epoch=to_chart_epoch(t),spot=sp,points=pts))
    return o
def go(dl):
    if dl is None: snaps={x:full[x][0] for x in D}
    else: snaps={x:shift(x,dl) for x in D}
    for x in D: lib._md[x]=(snaps[x],)+tuple(full[x][1:])
    return {x:lib.run(x,I9,day_stop=1000) for x in D}
if __name__=="__main__":
    sec=lambda z:d.datetime.fromisoformat(z).timestamp(); res={}
    for n,dl in (("paper clock (as recorded)",None),("ticks, +0s (control)",0),("+5s",5),("+10s",10),("+15s",15),("+20s",20),("+25s",25)): res[n]=go(dl)
    for x in D: lib._md[x]=full[x]
    cfg.DAY_STOP_LOSS_PER_LOT=1000.0; res["1-minute history"]={x:run(x,I9) for x in D}
    print("tick coverage within 200 points",round(cov[1]/cov[0],3)); base=res["paper clock (as recorded)"]
    for n,z in res.items():
        T=[t for x in D for t in z[x]]; m=N_=0
        for x in D:
            for u in base[x]: N_+=1; m+=any(t.strategy==u.strategy and t.strike==u.strike and t.option_type==u.option_type and abs(sec(t.entry_time)-sec(u.entry_time))<=180 for t in z[x])
        e=[t for t in z["2026-12-15"]]
        print(f"{n:28s} trades {len(T)} avg {st.mean(t.net_pnl for t in T):+.0f} total {sum(t.net_pnl for t in T):+,.0f} | same {m}/{N_} | 15 Dec {len(e)} {sum(t.net_pnl for t in e):+,.0f}")
    print("per strategy, net/trades, columns as above")
    for i in I9: print(f"{i:20s} "+" | ".join(f"{sum(t.net_pnl for x in D for t in z[x] if t.strategy==i)/1000:+5.0f}/{sum(t.strategy==i for x in D for t in z[x]):2d}" for z in res.values()))
    for x in ("2026-12-11","2026-12-14","2026-12-15"):
        tk=lib.load_ticks(x); sid={}
        for s in full[x][0]:
            for k,p in s.points.items(): sid[(k,"ce")]=p.ce_sid; sid[(k,"pe")]=p.pe_sid
        for nm,w in (("minute end",0),("half minute",30)):
            for lag in (-30,-15,-5,0,5,15):
                q=[]; sg=[]
                for a in load(x)[0]:
                    if round(E(a))%60!=w: continue
                    for k,p in a.points.items():
                        if abs(k-a.spot)<150:
                            for sd in("ce","pe"):
                                v=at(tk,sid.get((k,sd)),E(a)+lag,20)
                                if v: q.append(abs(getattr(p,sd+"_ltp")/v-1)); sg.append(getattr(p,sd+"_ltp")/v-1)
                print(x,nm,f"history vs our tick {lag:+d}s: n {len(q)} median abs {st.median(q):.2%} mean {st.mean(sg):+.2%}")
