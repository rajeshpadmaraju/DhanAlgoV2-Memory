"""S8 trades of 2025 and 2026 (16 Dec retest: real engine on the 1-minute option history, 10 lots, after charges) against
the market's state at the signal (last FINISHED 1-minute NIFTY candle: no look-ahead). Every condition and every pair of
conditions, judged on 2025 and on 2026 separately: only what holds in both years counts."""
import json, pickle, urllib.request, datetime as dt, statistics as st, itertools, random
from collections import defaultdict
c = json.load(urllib.request.urlopen(urllib.request.Request(
    "http://localhost:8000/api/v1/market/nifty-history?tf=1m&start=2024-12-01", headers={"Accept-Encoding": "identity"}), timeout=180))["candles"]
T=[x["time"] for x in c]; C=[x["close"] for x in c]; H=[x["high"] for x in c]; L=[x["low"] for x in c]; AT={t:i for i,t in enumerate(T)}
def ema(v,n):
    o=[None]*len(v);k=2/(n+1);s=sum(v[:n])/n;o[n-1]=s
    for i in range(n,len(v)): s=v[i]*k+s*(1-k);o[i]=s
    return o
def sma(v,n):
    o=[None]*len(v);r=0.0
    for i,x in enumerate(v):
        r+=x
        if i>=n:r-=v[i-n]
        if i>=n-1:o[i]=r/n
    return o
def wilder(v,n,start=0):
    o=[None]*len(v);s=0.0
    for i in range(start,len(v)):
        if i<start+n:
            s+=v[i]
            if i==start+n-1:o[i]=s/n
        else:o[i]=(o[i-1]*(n-1)+v[i])/n
    return o
E20,E50,S200=ema(C,20),ema(C,50),sma(C,200)
g=[0]+[max(C[i]-C[i-1],0) for i in range(1,len(C))]; l=[0]+[max(C[i-1]-C[i],0) for i in range(1,len(C))]
ag,al=wilder(g,14,1),wilder(l,14,1); RSI=[None if a is None else (100 if b==0 else 100-100/(1+a/b)) for a,b in zip(ag,al)]
tr=[H[0]-L[0]]+[max(H[i]-L[i],abs(H[i]-C[i-1]),abs(L[i]-C[i-1])) for i in range(1,len(C))]
pd=[0]+[(H[i]-H[i-1]) if (H[i]-H[i-1])>(L[i-1]-L[i]) and H[i]>H[i-1] else 0 for i in range(1,len(C))]
md=[0]+[(L[i-1]-L[i]) if (L[i-1]-L[i])>(H[i]-H[i-1]) and L[i-1]>L[i] else 0 for i in range(1,len(C))]
a_tr,a_p,a_m=wilder(tr,14,1),wilder(pd,14,1),wilder(md,14,1)
dx=[0 if (x is None or not x or (p+m)==0) else 100*abs(p-m)/(p+m) for x,p,m in zip(a_tr,a_p,a_m)]
ADX=wilder(dx,14,30)
day=lambda i: T[i]//86400
first_of_day={}; 
for i in range(len(T)): first_of_day.setdefault(day(i),i)
prev_close={}; ds=sorted(first_of_day)
for a,b in zip(ds,ds[1:]): prev_close[b]=C[first_of_day[b]-1]

def features(t, nth, prev):
    e=dt.datetime.fromisoformat(t["e"]); i=AT.get(int(e.replace(tzinfo=dt.timezone.utc).timestamp())//60*60-60)
    if i is None or None in (E20[i],E50[i],S200[i],RSI[i],ADX[i]): return None
    ce=t["ot"]=="CE"; w=lambda up: "with" if up==ce else "against"
    d0=first_of_day[day(i)]; hi=max(H[d0:i+1]); lo=min(L[d0:i+1]); pos=(C[i]-lo)/(hi-lo) if hi>lo else .5
    pos=pos if ce else 1-pos                                    # 1 = price already far in the signal's direction
    j=i; up=E50[i]>S200[i]
    while j>0 and S200[j-1] is not None and (E50[j-1]>S200[j-1])==up and day(j-1)==day(i): j-=1
    crossed_today = j>d0 and S200[j-1] is not None and (E50[j-1]>S200[j-1])!=up
    mins=i-j
    pc=prev_close.get(day(i)); hm=e.strftime("%H:%M")
    r=RSI[i] if ce else 100-RSI[i]
    return {
      "side":t["ot"], "signal":t["sig"].replace("S8_",""),
      "time":"09:15-10:30" if hm<"10:30" else "10:30-11:30" if hm<"11:30" else "11:30-12:30" if hm<"12:30" else "12:30-13:30" if hm<"13:30" else "13:30+",
      "EMA50/SMA200":w(up), "EMA20/EMA50":w(E20[i]>E50[i]), "price/EMA50":w(C[i]>E50[i]),
      "RSI":"with (>55)" if r>55 else "against (<45)" if r<45 else "neutral",
      "ADX":"<20" if ADX[i]<20 else "20-30" if ADX[i]<30 else ">30",
      "day move":"n/a" if pc is None else w(C[i]>pc),
      "place in day range":"far in signal's way" if pos>.67 else "middle" if pos>.33 else "far the other way",
      "cross":("today, <30 min ago" if mins<30 else "today, 30-120 min" if mins<120 else "today, >2 h") if crossed_today else "not today",
      "trade of the day":"1st" if nth==1 else "2nd" if nth==2 else "3rd+",
      "after":"first" if prev is None else "a win" if prev>0 else "a loss",
      "weekday":e.strftime("%a"),
      "option price":"<60" if t["ep"]<60 else "60-120" if t["ep"]<120 else "120-200" if t["ep"]<200 else ">200",
    }
R=pickle.load(open("/Users/rajesh/Developer/DhanAlgoBackendV2/data/server/history/retest.pkl","rb"))
rows=[]
for d,(trades,_) in sorted(R.items()):
    s8=sorted([t for t in trades if t["s"]=="S8_ADAPTIVE"],key=lambda t:t["e"]); prev=None
    for n,t in enumerate(s8,1):
        f=features(t,n,prev); prev=t["net"]
        if f: rows.append({"day":d,"year":d[:4],"net":t["net"],"f":f})
Y={y:[r for r in rows if r["year"]==y] for y in ("2025","2026")}
def stat(xs):
    n=len(xs)
    if n==0: return (0,0,0,0)
    v=[x["net"] for x in xs]; m=st.mean(v); sd=st.pstdev(v) if n>1 else 0
    return (n, m, sum(x>0 for x in v)/n, m/(sd/n**.5) if sd else 0)
fmt=lambda s: f"{s[0]:4d} {s[1]:+7,.0f} {s[2]:4.0%} t{s[3]:+5.1f}"
print(f"S8 trades with a full reading: 2025 {len(Y['2025'])} ({fmt(stat(Y['2025']))}), 2026 {len(Y['2026'])} ({fmt(stat(Y['2026']))})\n")
print("== 1. EVERY SINGLE CONDITION (trades, ₹ per trade, won, t) ==")
print(f"{'condition':46s} | {'2025':26s} | {'2026':26s} | verdict")
feats=list(rows[0]["f"]); singles=[]
for k in feats:
    for v in sorted({r["f"][k] for r in rows}):
        a,b=stat([r for r in Y["2025"] if r["f"][k]==v]),stat([r for r in Y["2026"] if r["f"][k]==v])
        verdict="GOOD both years" if a[1]>0 and b[1]>0 and min(a[0],b[0])>=25 else "bad both years (worse than avg)" if a[1]<-1900 and b[1]<-1900 and min(a[0],b[0])>=25 else ""
        singles.append((k,v,a,b)); print(f"{k+' = '+v:46s} | {fmt(a)} | {fmt(b)} | {verdict}")
    print()
print("== 2. PAIRS OF CONDITIONS: positive in BOTH years, at least 30 trades in each ==")
conds=[(k,v) for k in feats for v in sorted({r["f"][k] for r in rows})]
pairs=[]; tested=0
for (k1,v1),(k2,v2) in itertools.combinations(conds,2):
    if k1==k2: continue
    a=stat([r for r in Y["2025"] if r["f"][k1]==v1 and r["f"][k2]==v2]); b=stat([r for r in Y["2026"] if r["f"][k1]==v1 and r["f"][k2]==v2])
    if min(a[0],b[0])>=30:
        tested+=1; pairs.append((k1,v1,k2,v2,a,b))
good=[p for p in pairs if p[4][1]>0 and p[5][1]>0]
pos25=[p for p in pairs if p[4][1]>0]
print(f"pairs with enough trades: {tested}; positive in 2025: {len(pos25)}; of those also positive in 2026: {len(good)}")
for p in sorted(good,key=lambda p:-min(p[4][3],p[5][3])):
    print(f"  {p[0]} = {p[1]}  AND  {p[2]} = {p[3]:22s} | 2025 {fmt(p[4])} | 2026 {fmt(p[5])}")
# chance level: shuffle the 2026 results among the 2026 trades and count again
random.seed(1); ch=[]
for _ in range(200):
    nets=[r["net"] for r in Y["2026"]]; random.shuffle(nets); sh={id(r):n for r,n in zip(Y["2026"],nets)}
    k=0
    for p in pos25:
        xs=[sh[id(r)] for r in Y["2026"] if r["f"][p[0]]==p[1] and r["f"][p[2]]==p[3]]
        k+= st.mean(xs)>0
    ch.append(k)
print(f"by pure chance (2026 results shuffled, 200 times) that count would be {st.mean(ch):.1f} on average, up to {sorted(ch)[189]} in 95% of tries")
print("\n== 3. PAIRS that are BAD in both years (the risky moments): per trade below -3,000 both years, 30+ trades each ==")
bad=[p for p in pairs if p[4][1]<-3000 and p[5][1]<-3000]
for p in sorted(bad,key=lambda p:p[4][1]+p[5][1])[:20]:
    print(f"  {p[0]} = {p[1]}  AND  {p[2]} = {p[3]:22s} | 2025 {fmt(p[4])} | 2026 {fmt(p[5])}")
print("\n== 4. A RULE CHOSEN ON 2025 ONLY, then tried on 2026 ==")
def best_on(train):
    out=[]
    for (k1,v1),(k2,v2) in itertools.combinations(conds,2):
        if k1==k2: continue
        a=stat([r for r in train if r["f"][k1]==v1 and r["f"][k2]==v2])
        if a[0]>=40: out.append((a[3],k1,v1,k2,v2,a))
    return sorted(out,reverse=True)
for rank,(t,k1,v1,k2,v2,a) in enumerate(best_on(Y["2025"])[:10],1):
    b=stat([r for r in Y["2026"] if r["f"][k1]==v1 and r["f"][k2]==v2])
    print(f"  #{rank} best of 2025: {k1} = {v1} AND {k2} = {v2:22s} | 2025 {fmt(a)} | 2026 {fmt(b)}")
print("  skip the 10 worst pairs of 2025, take all other S8 trades:")
worst=[w[1:5] for w in best_on(Y["2025"])[-10:]]
keep=lambda r: not any(r["f"][k1]==v1 and r["f"][k2]==v2 for k1,v1,k2,v2 in worst)
for y in ("2025","2026"): print(f"    {y}: kept {fmt(stat([r for r in Y[y] if keep(r)]))} | skipped {fmt(stat([r for r in Y[y] if not keep(r)]))}")
pickle.dump(rows,open("rows.pkl","wb"))
