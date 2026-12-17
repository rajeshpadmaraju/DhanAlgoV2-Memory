import pickle; from y26 import *
R=pickle.load(open(HERE+"/y26.pkl","rb")); T=[r for _,i,o in R if o for r in o[(.5,.0025)][0]]; n=0
big=sorted(T,key=lambda r:-abs(r['net']))[:8]
for r in T:
    S=load(r['day'])[0]; w=[s for s in S if r['e']<=s.ts[11:16]<=r['x']]; a,b=w[0],w[-1]
    raw=[(s.points[k].ce_ltp if c else s.points[k].pe_ltp) if k in s.points else None for s in(a,b) for k,c in((r['ce'],1),(r['pe'],0))]
    if None in raw: n+=1
    if r in big:
        print(r['day'],r['e'],r['x'],r['reg'],r['why'],"CE",r['ce'],"PE",r['pe'],"cr",r['cr'],"exit",r['xp'],"net",round(r['net']),"spot",r['s0'],r['s1'],"vix",r['vix'],"raw data entry CE,PE exit CE,PE:",raw)
        print("    ",[(s.ts[11:16],s.spot,s.points[r['ce']].ce_ltp if r['ce'] in s.points else None,s.points[r['pe']].pe_ltp if r['pe'] in s.points else None) for s in w[::max(1,len(w)//7)]])
print("trades with a leg outside the data at entry or exit:",n,"of",len(T)); print("days traded",len({r['day'] for r in T}))
