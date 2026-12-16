"""Is the history's OI stamped early? When the OI near the money steps, with which minute's NIFTY move does the step go together? (2022-2024; and our own live recordings of Dec 2026 for comparison.)"""
from sc import *; import warnings; warnings.filterwarnings("ignore"); import collections
L=range(-12,13)
def one(x):
    z=day(x); n=375; R=np.arange(n); s=z.s; at=np.round(s/50)*50; ki=np.array([z.ki(k) if z.ki(k) is not None else 6 for k in at]); F=at+z.C[R,ki,0]-z.C[R,ki,1]; F=np.where(np.isnan(F)|(abs(F-s)>250),s,F); r=np.r_[0,np.diff(F)]
    d_=np.zeros(n); ch=np.zeros(n)
    for q in range(1,n):
        c=np.clip(np.arange(ki[q]-6,ki[q]+7),0,len(z.K)-1); a,b=z.OI[q][c],z.OI[q-1][c]; g=~np.isnan(a)&~np.isnan(b); e=np.where(g,a-b,0); ch[q]=np.mean(e!=0); d_[q]=(e[:,1].sum()-e[:,0].sum())/max(np.nansum(np.where(g,b,0)),1)
    st=np.where(ch>.3)[0]; st=st[(st>20)&(st<355)]
    if len(st)<20: return None
    u=np.std(r[5:]); v=np.std(d_[st]); return x[:4],[np.mean(d_[st]/v*r[st+k]/u) for k in L],[np.mean(r[st]*0+1)],np.bincount(st%3,minlength=3),len(st)
if __name__=="__main__":
    T=[x for y in (2022,2023,2024) for x in days(y)]; R=[q for q in pmap(one,T) if q]
    print("correlation of an OI step (puts added minus calls) at minute t with NIFTY's move in minute t+k"); print("k       "+" ".join(f"{k:+5d}" for k in L))
    for y in ("2022","2023","2024"): m=np.mean([q[1] for q in R if q[0]==y],axis=0); print(y,"   "+" ".join(f"{v:+.2f}" for v in m),"| steps per day",round(np.mean([q[4] for q in R if q[0]==y])),"| minute mod 3",sum(q[3] for q in R if q[0]==y))
