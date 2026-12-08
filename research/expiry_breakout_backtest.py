"""Research backtester for a breakout ('go with the move') option-buying rule.
Read-only on recordings. Buy at ask, sell at bid, Dhan charges, 10 lots (650 qty)."""
import json, sys, itertools, statistics
from pathlib import Path
sys.path.insert(0, "/Users/rajesh/Developer/DhanAlgoBackendV2")
from app.modules.strategies.charges import compute_charges
DAYS=["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-08"]
EXPIRY={"2026-12-01","2026-12-08"}
REC=Path("/Users/rajesh/Developer/DhanAlgoBackendV2/data/recordings")
QTY=650
def load(d):
    out=[]
    for l in open(REC/f"snapshots-{d}.jsonl"):
        s=json.loads(l); s["m"]=int(s["ts"][11:13])*60+int(s["ts"][14:16])+int(s["ts"][17:19])/60
        s["pt"]={p["strike"]:p for p in s["points"]}; out.append(s)
    return out
DATA={d:load(d) for d in DAYS}

def run(snaps, L=30, buf=5, stop=0.20, trail=0.20, hold=20, cool=10, start=585, end=870, mode="breakout", arm=0.10, delay=0):
    trades=[]; pos=None; last_exit=-1e9
    for i,s in enumerate(snaps):
        m=s["m"]
        if pos:
            p=s["pt"].get(pos["k"])
            bid=(p or {}).get(pos["side"]+"_bid") or (p or {}).get(pos["side"]+"_ltp") or 0
            if bid>0:
                pos["peak"]=max(pos["peak"],bid)
                why=None
                if bid<=pos["entry"]*(1-stop): why="stop"
                elif pos["peak"]>=pos["entry"]*(1+arm) and bid<=pos["peak"]*(1-trail): why="trail"
                elif m-pos["m"]>=hold: why="time"
                elif m>=900: why="eod"
                if why:
                    bv=pos["entry"]*QTY; sv=bid*QTY
                    ch=compute_charges(bv,sv,2)["total"]
                    trades.append(dict(t=pos["ts"],x=s["ts"][11:16],side=pos["side"].upper(),k=pos["k"],e=pos["entry"],o=bid,why=why,net=sv-bv-ch,gross=sv-bv))
                    pos=None; last_exit=m
            continue
        if not (start<=m<=end) or m-last_exit<cool: continue
        win=[x["spot"] for x in snaps[max(0,i-200):i] if m-L<=x["m"]<m]
        if len(win)<L*2*0.7: continue
        hi,lo=max(win),min(win); side=None
        if s["spot"]>hi+buf: side="ce"
        elif s["spot"]<lo-buf: side="pe"
        if side is None: continue
        if mode=="fade": side="pe" if side=="ce" else "ce"
        k=s["atm"]; p=s["pt"].get(k)
        if not p: continue
        ask=p.get(side+"_ask") or p.get(side+"_ltp") or 0
        if ask<8: continue
        if delay and i+1<len(snaps):          # order goes in one snapshot (30s) late
            s2=snaps[i+1]; p2=s2["pt"].get(k) or {}
            ask=p2.get(side+"_ask") or p2.get(side+"_ltp") or 0
            if ask<8: continue
            m=s2["m"]
        pos=dict(side=side,k=k,entry=ask,peak=ask,m=m,ts=s["ts"][11:16])
    return trades

if __name__=="__main__":
    print("Recording coverage:", {d[5:]:f"{DATA[d][0]['ts'][11:16]}-{DATA[d][-1]['ts'][11:16]} ({len(DATA[d])})" for d in DAYS})
    grid=list(itertools.product([20,30,45],[0,5,10],[0.15,0.20,0.25],[10,20,30]))
    rows=[]
    for L,buf,stop,hold in grid:
        per={d:run(DATA[d],L=L,buf=buf,stop=stop,hold=hold) for d in DAYS}
        nets={d:sum(t["net"] for t in per[d]) for d in DAYS}
        rows.append(((L,buf,stop,hold),nets,sum(len(v) for v in per.values()),sum(1 for v in per.values() for t in v if t["net"]>0)))
    tot=[sum(r[1].values()) for r in rows]
    print(f"\nBREAKOUT family: {len(rows)} parameter sets. Total net over 6 days: median {statistics.median(tot):+,.0f}, best {max(tot):+,.0f}, worst {min(tot):+,.0f}, profitable sets {sum(1 for t in tot if t>0)}/{len(tot)}")
    for d in DAYS:
        v=[r[1][d] for r in rows]
        print(f"  {d} {'EXPIRY' if d in EXPIRY else '      '} median {statistics.median(v):+,.0f}  best {max(v):+,.0f}  worst {min(v):+,.0f}  profitable sets {sum(1 for x in v if x>0)}/{len(v)}")
    rows.sort(key=lambda r:-sum(r[1].values()))
    print("\nTop 5 and bottom 3 parameter sets (L min, buffer pts, stop, max hold min):")
    for r in rows[:5]+rows[-3:]:
        print(" ",r[0]," | ".join(f"{d[8:]}:{r[1][d]:+,.0f}" for d in DAYS),f"| total {sum(r[1].values()):+,.0f} | trades {r[2]} win {100*r[3]/max(r[2],1):.0f}%")
