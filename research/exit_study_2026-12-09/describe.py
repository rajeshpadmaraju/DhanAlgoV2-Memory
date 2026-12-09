import pickle, sys
from pathlib import Path
T = pickle.load(open(Path(__file__).parent / "paths.pkl", "rb"))
T = [t for t in T if t["src"] == "ticks"]
def seg(t, a, b): return [px for dt, px in t["path"] if a <= dt <= b]
print("day   entry    opt    entry  exit   net   hold  | in-trade: min%  max%  everPos_afterNeg | after exit (vs exit px): 5m[min,max] 15m[min,max] 30m[min,max]  maxVsEntry30m")
rows=[]
for t in T:
    e, x, h = t["entry"], t["exit"], t["hold"]
    inn = seg(t, 0, h)
    mn, mx = min(inn)/e-1, max(inn)/e-1
    # after first being >=2% down, did it come back above entry+0.3%?
    went_neg=False; back=False
    for dt,px in t["path"]:
        if dt>h: break
        if px<=e*0.98: went_neg=True
        elif went_neg and px>=e*1.003: back=True
    post={}
    for m in (5,15,30):
        s=seg(t,h,h+m*60)
        post[m]=(min(s)/x-1, max(s)/x-1) if s else (0,0)
    s30=seg(t,h,h+30*60); mve=max(s30)/e-1 if s30 else 0
    rows.append((t,mn,mx,went_neg,back,post,mve))
    print(f'{t["day"][8:]} {t["entry_time"][11:16]} {int(t["strike"])}{t["opt"]} {e:7.2f} {x:7.2f} {t["net"]:7.0f} {h/60:5.1f}m | {mn:6.1%} {mx:6.1%} {"neg>back" if back else ("neg" if went_neg else "-"):9s}| '
          + " ".join(f'[{post[m][0]:5.1%},{post[m][1]:5.1%}]' for m in (5,15,30)) + f'  {mve:6.1%}')
L=[r for r in rows if r[0]["net"]<0]; W=[r for r in rows if r[0]["net"]>=0]
print(f"\n{len(T)} trades with ticks: {len(W)} winners (net {sum(r[0]['net'] for r in W):,.0f}), {len(L)} losers (net {sum(r[0]['net'] for r in L):,.0f})")
print("Losers: was up >=1% at some point in the trade:", sum(1 for r in L if r[2]>=0.01), "| >=2%:", sum(1 for r in L if r[2]>=0.02), "| >=3%:", sum(1 for r in L if r[2]>=0.03), "| >=5%:", sum(1 for r in L if r[2]>=0.05), "of", len(L))
print("Losers: went >=2% down then came back above entry before the exit:", sum(1 for r in L if r[4]))
print("Winners: went >=2% down first:", sum(1 for r in W if r[3]), "of", len(W), "| >=5% down:", sum(1 for r in W if r[1]<=-0.05))
for m in (5,15,30):
    print(f"Losers, {m} min after the exit: price went back above ENTRY at some point:", sum(1 for r in L if (max(seg(r[0],r[0]['hold'],r[0]['hold']+m*60) or [0]) >= r[0]['entry']*1.003)), "of", len(L),
          "| fell a further 5%+:", sum(1 for r in L if r[5][m][0]<=-0.05), "| fell a further 10%+:", sum(1 for r in L if r[5][m][0]<=-0.10))
import statistics
print("Losers: median hold", statistics.median(r[0]['hold'] for r in L)/60, "min; winners:", statistics.median(r[0]['hold'] for r in W)/60)
print("Losers: time in trade when first 1% down (min):", [round(next((dt for dt,px in r[0]['path'] if px<=r[0]['entry']*0.99),-60)/60,1) for r in L])
