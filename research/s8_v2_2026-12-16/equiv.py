"""argv[1] = code folder: replay every strategy on the recorded days, pickle the trades. Built V2 is compared with the researched rule."""
import sys; CODE=sys.argv[1]; sys.path.insert(0,CODE)
import app.modules.strategies.replay as rp; assert rp.__file__.startswith(CODE),rp.__file__
R="/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research"; sys.path.insert(0,R+"/s8_v2_2026-12-16")
import pickle, multiprocessing as mp
import s8v2 as S; from s8v2 import *
import app.modules.strategies.engine as em; assert em.__file__.startswith(CODE)
IDS=list(rp.DETECTORS); key=lambda t:(t.strategy,t.entry_time,t.strike,t.option_type.value,t.entry_price,t.exit_time,t.exit_price,t.exit_reason,round(t.net_pnl,2),t.quantity)
def allrun(a):
    x,dl=a
    if dl is not None: lib._md[x]=(shift(x,dl),)+tuple(full[x][1:])
    return x,dl,[key(t) for t in lib.run(x,IDS,day_stop=1000)]
if __name__=="__main__":
    with ProcessPoolExecutor(8,mp_context=mp.get_context("fork")) as p: o={(x,dl):r for x,dl,r in p.map(allrun,[(x,dl) for x in DD for dl in (None,10,20)])}
    pickle.dump((IDS,o),open(sys.argv[2],"wb")); print(len(IDS),"strategies",sum(len(r) for (x,d_),r in o.items() if d_ is None),"trades")
    if "S8_ADAPTIVE_V2" in IDS:
        S.V["cand"]=dict(wall10=.02,chase=15,lock=10); bad=0
        for dl in (None,10,20):
            _,_,want=S.job(("cand",dl)); tot=0
            for x in DD:
                got=[(t[1][11:19],int(t[2]),t[3],t[4],t[6],t[7],round(t[8])) for t in o[(x,dl)] if t[0]=="S8_ADAPTIVE_V2"]; w=[t[:3]+t[4:] for t in want[x]]; tot+=sum(g[-1] for g in got) if x!=TODAY else 0
                if got!=w: bad+=1; print("DIFF",x,dl,got,w)
            print("clock",dl,"built V2, 9 days",tot)
        print("days that differ from the researched rule:",bad)
