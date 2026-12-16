"""(1) the main stop/target pairs with the 30-second check moved by 10 and 20 seconds; (2) how far trades go against / for us before their own exit."""
from grid import *; import bisect, collections, datetime as dt, statistics as st
PAIRS=[(None,None),(.05,.10),(.05,None),(.10,None),(.15,None),(.20,None),(.20,.20),(.15,.30),(.07,.20),(None,.10),(.10,.20)]
if __name__=="__main__":
    for x in D10: lib.load_ticks(x)
    Z0=pickle.load(open(B+"/data/server/history/limits10.pkl","rb"))
    J=[(x,sl,tg,dl) for sl,tg in PAIRS for dl in (10,20) for x in D10]
    with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: Z=dict(p.map(job,J,chunksize=4))
    Z.update(Z0); pickle.dump(Z,open(B+"/data/server/history/limits10_shift.pkl","wb")); S=sorted({t[0] for v in Z0.values() for t in v})
    tot=lambda s,sl,tg,dl:sum(t[9] for x in D10 for t in Z[(x,sl,tg,dl)] if t[0]==s); f=lambda v:"-" if v is None else f"{v:.0%}"
    print("all strategies added up (thousand rupees): server clock, +10 s, +20 s | strategies better than as they are")
    for sl,tg in PAIRS: print(f"stop {f(sl):>4s} target {f(tg):>4s} | "+"  ".join(f"{sum(tot(s,sl,tg,dl) for s in S)/1000:+7.0f}" for dl in (None,10,20))+" | "+"  ".join(str(sum(tot(s,sl,tg,dl)>tot(s,None,None,dl)+1 for s in S)) for dl in (None,10,20)))
    print("\naverage of the three clocks per strategy, thousand rupees: "+" | ".join(f"{f(a)}/{f(b)}" for a,b in PAIRS))
    for s in S: print(f"{s:20s} "+" ".join(f"{st.mean(tot(s,a,b,dl) for dl in (None,10,20))/1000:+7.0f}" for a,b in PAIRS))
    # how the trades move before their own exit (different trades only)
    U={}; sid={}
    for x in D10:
        for s_ in full[x][0][::40]:
            for k,q in s_.points.items(): sid[(x,int(k),"CE")]=str(q.ce_sid); sid[(x,int(k),"PE")]=str(q.pe_sid)
        for t in Z0[(x,None,None,None)]:
            if t[0] in("S7_EXPIRY_SCALP",) or True: U.setdefault((x,t[1],t[2],t[3],t[6]),t)
    w=[];l=[]
    for (x,a,k,o,e),t in U.items():
        T=lib.load_ticks(x).get(sid.get((x,k,o))); 
        if not T: continue
        g=lambda h:dt.datetime.fromisoformat(f"{x}T{h}+05:30").timestamp(); v=T[1][bisect.bisect_right(T[0],g(a)):bisect.bisect_right(T[0],g(e))]
        if not v: continue
        (w if t[9]>0 else l).append((min(v)/t[5]-1,max(v)/t[5]-1))
    print("\ndifferent trades: winners",len(w),"losers",len(l)); 
    for q in (.02,.05,.10): print(f"  winners that were {q:.0%} or more down before they won: {sum(a<=-q for a,_ in w)} of {len(w)} ({sum(a<=-q for a,_ in w)/len(w):.0%}) | losers that had been {q:.0%} or more up: {sum(b>=q for _,b in l)} of {len(l)} ({sum(b>=q for _,b in l)/len(l):.0%})")
