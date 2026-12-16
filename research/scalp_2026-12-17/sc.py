"""
Scalping study: bench for short stop / short target trades on 1-minute option bars (2022 - 15 Dec 2026).
Decide on the close of minute t, buy at the OPEN of t+1. Costs as measured on our recordings: half spread 0.15% (never under 0.05) on every
market order, a stop sells 0.30% below its level (or at the bar's open if it gapped through), a target is a resting limit: it fills at its price
only when the option trades 0.05 above it. When one bar touches both, the STOP counts (the bar does not tell the order). Charges from the product. 650 units.
"""
import sys, os; sys.path.insert(0, "/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/r_strategies_2026-12-16"); os.environ["R_UNLOCK_2026"]="1"
from bench import *
HS=.0015; SS=.0030
def scalp(O,H,L,C,e,stop,target,cap):
    """O,H,L,C: one option's bars of the day. Buy at O[e]. stop/target as fractions. Returns (net rupees, minutes, 'T'/'S'/'M', both-in-one-bar) or None."""
    p=O[e]
    if np.isnan(p) or p<5: return None
    b=p+max(.05,p*HS); sl=b*(1-stop); tp=np.ceil(b*(1+target)/.05-1e-9)*.05; last=p; end=min(e+cap,374)
    for q in range(e,end):
        if np.isnan(H[q]): continue
        if L[q]<=sl:
            o=O[q] if q>e else np.inf; x=min(sl,o); x=x-max(.05,x*SS); return pnl(b,x),q-e+1,"S",H[q]>=tp+.05
        if H[q]>=tp+.05: return pnl(b,tp),q-e+1,"T",False
        last=C[q]
    x=last-max(.05,last*HS); return pnl(b,x),end-e,"M",False
def pnl(b,x,q=QTY): return (x-b)*q-charges(b*q,x*q,2)
YRS=range(2022,2027); DAYS5=[x for x in ALL if x[:4]>="2022"]
