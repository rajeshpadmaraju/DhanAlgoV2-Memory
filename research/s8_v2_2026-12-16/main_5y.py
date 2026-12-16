"""S8 against S8 V2 only (first part of five_years.py), so the answer does not wait for the placebo runs."""
import five_years as F; from five_years import *
if __name__=="__main__":
    O=B+"/data/server/history/s8v2_5y_main.pkl"
    if not os.path.exists(O):
        hist.context_days()
        with ProcessPoolExecutor(12,mp_context=mp.get_context("fork")) as p: R=[t for r in p.map(job,[(x,None,0) for x in DAYS],chunksize=8) for t in r]
        pickle.dump(([t for t in R if t[1]=="S8"],[t for t in R if t[1]!="S8"]),open(O,"wb"))
    A,V=pickle.load(open(O,"rb")); P=lambda T,f:[t for t in T if f(t)]; fd=lambda t:t[5]!="MOMO"
    print(len(DAYS),"days",DAYS[0],DAYS[-1]); print(line(A,"S8")); print(line(V,"S8 V2")); print(line(P(A,fd),"S8 fades")); print(line(P(V,fd),"S8 V2 fades")); print(line(P(A,lambda t:not fd(t)),"expiry mornings (same in both)"))
    for y in ("2022","2023","2024","2025","2026"):
        a,v=P(A,lambda t:t[0][:4]==y),P(V,lambda t:t[0][:4]==y); print(f"{y}: S8 {len(a)} trades {sum(t[6] for t in a):+,} ({st.mean(t[6] for t in a):+,.0f} each) | V2 {len(v)} trades {sum(t[6] for t in v):+,} ({st.mean(t[6] for t in v):+,.0f} each)")
    print("S8's fades by what V2 says at the buy:"); [print("  ",line(P(A,lambda t:fd(t) and t[8]==g),g)) for g in ("good","wall","late")]
    day=lambda T:{x:sum(t[6] for t in T if t[0]==x) for x in {t[0] for t in T}}; a,v=day(A),day(V); df=[v.get(x,0)-a.get(x,0) for x in DAYS]; print(f"V2 minus S8 per day: mean {st.mean(df):+.0f} t {st.mean(df)/st.stdev(df)*len(df)**.5:+.1f}; better on {sum(q>0 for q in df)} days, worse on {sum(q<0 for q in df)}, same on {sum(q==0 for q in df)}")
    pos=lambda dd:sum(q>0 for q in (lambda m:[sum(dd[x] for x in dd if x[:7]==k) for k in m])(sorted({x[:7] for x in dd}))); print("months in profit: S8",pos(a),"V2",pos(v),"of",len({x[:7] for x in DAYS}))
    for lo,lab in (("2026-06","Jun-15 Dec 2026, open interest every minute as live"),): print(line(P(A,lambda t:t[0]>=lo),"S8 "+lab)); print(line(P(V,lambda t:t[0]>=lo),"V2 "+lab))
    dte={x:sum(x<y<=hist.EXP[x] for y in sorted(DAYS+MISSING)) for x in DAYS}; print("fades by trading days to expiry: "+" | ".join(f"{k}: S8 {st.mean([t[6] for t in A if fd(t) and dte[t[0]]==k] or [0]):+,.0f}, V2 {st.mean([t[6] for t in V if fd(t) and dte[t[0]]==k] or [0]):+,.0f}" for k in (1,2,3,4)))
