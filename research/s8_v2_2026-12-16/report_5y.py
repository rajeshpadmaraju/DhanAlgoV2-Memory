import five_years as F; from five_years import *
A,V,Z=pickle.load(open(B+"/data/server/history/s8v2_5y.pkl","rb")); P=lambda T,f=lambda t:True:[t for t in T if f(t)]
print(line(A,"S8")); print(line(V,"S8 V2")); z=[sum(t[6] for t in r) for r in Z]; n=[len(r) for r in Z]; print(f"placebo (20 random versions): trades {st.mean(n):.0f}, total mean {st.mean(z):+,.0f}, from {min(z):+,} to {max(z):+,}, better than V2 in {sum(q>sum(t[6] for t in V) for q in z)} of 20; avg per trade {st.mean(st.mean(t[6] for t in r) for r in Z):+,.0f}")
fd=lambda t:t[5]!="MOMO"; print(line(P(A,fd),"S8 fades only")); print(line(P(V,fd),"S8 V2 fades only")); print(line(P(A,lambda t:not fd(t)),"S8 expiry mornings (same in V2)"))
for y in ("2022","2023","2024","2025","2026"):
    a,v=P(A,lambda t:t[0][:4]==y),P(V,lambda t:t[0][:4]==y); print(f"{y}: S8 {len(a)} trades {sum(t[6] for t in a):+,} ({st.mean(t[6] for t in a):+,.0f} each) | V2 {len(v)} trades {sum(t[6] for t in v):+,} ({st.mean(t[6] for t in v):+,.0f} each) | placebo {st.mean(sum(t[6] for t in r if t[0][:4]==y) for r in Z):+,.0f}")
print("S8's fades by what V2 says at the buy:"); [print("  ",line(P(A,lambda t:fd(t) and t[8]==g),g)) for g in ("good","wall","late")]
day=lambda T:{x:sum(t[6] for t in T if t[0]==x) for x in {t[0] for t in T}}; a,v=day(A),day(V); df=[v.get(x,0)-a.get(x,0) for x in DAYS]; print(f"V2 minus S8 per day: mean {st.mean(df):+.0f} t {st.mean(df)/st.stdev(df)*len(df)**.5:+.1f}; better {sum(q>0 for q in df)} worse {sum(q<0 for q in df)} same {sum(q==0 for q in df)}")
pd=[]; 
for r in Z: q=day(r); pd.append([q.get(x,0) for x in DAYS])
m=[st.mean(c) for c in zip(*pd)]; df=[v.get(x,0)-b for x,b in zip(DAYS,m)]; print(f"V2 minus placebo per day: mean {st.mean(df):+.0f} t {st.mean(df)/st.stdev(df)*len(df)**.5:+.1f}")
print("days to expiry (fades): "+" | ".join(f"{k}: S8 {st.mean([t[6] for t in A if fd(t) and dt[t[0]]==k] or [0]):+,.0f} V2 {st.mean([t[6] for t in V if fd(t) and dt[t[0]]==k] or [0]):+,.0f}" for dt in [{x:sum(x<y<=hist.EXP[x] for y in sorted(DAYS+MISSING)) for x in DAYS}] for k in (1,2,3,4)))
f=P(A,lambda t:t[0]>="2026-06"); g=P(V,lambda t:t[0]>="2026-06"); print(line(f,"S8 Jun-Dec 2026 (1-minute OI)")); print(line(g,"V2 Jun-Dec 2026 (1-minute OI)"))
