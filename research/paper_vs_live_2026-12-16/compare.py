"""Every live trade (7-15 Dec) against its own paper copy, at the live quantity, before charges."""
import json,statistics as st,collections
X=json.load(open(__file__.rsplit("/",1)[0]+"/live_paper_pairs.json")); G=collections.defaultdict(list)
for x in X:
    p=x["paper"]; q=x["bq"]; x["live"]=x["sv"]-x["bv"]
    k="not bought" if not q else "sold by hand" if x["reason"]=="sold_outside" else "handled by the algo"
    want=q or 325; x["pap"]=p["gross"]*want/p["qty"]; G[k].append(x)
for k,v in G.items(): print(f"{k:20s} n {len(v):2d} live {sum(x['live'] for x in v):+9,.0f} paper {sum(x['pap'] for x in v):+9,.0f} diff {sum(x['live']-x['pap'] for x in v):+9,.0f}")
A=G["handled by the algo"]; B=[x for x in X if x["bq"]]
e=[(x["paper"]["entry"]-x["bv"]/x["bq"])/x["paper"]["entry"]*100 for x in B]; s=[(x["sv"]/x["sq"]-x["paper"]["exit"])/x["paper"]["exit"]*100 for x in A if x["paper"]["why"]!="t2_full"]
print(f"buy: live cheaper in {sum(i>0 for i in e)}/{len(e)}, mean {st.mean(e):+.2f}% median {st.median(e):+.2f}% worst {min(e):+.2f}%")
print(f"sell: live higher in {sum(i>0 for i in s)}/{len(s)}, mean {st.mean(s):+.2f}% median {st.median(s):+.2f}% worst {min(s):+.2f}%")
for q in (65,325,650,1300):
    v=[i for x,i in zip(B,e) if x["bq"]==q]; print("  qty",q,"n",len(v),f"buy edge {st.mean(v):+.2f}%")
print("sells needing more than one order (algo):",sum(sum(o[0]=="SELL" for o in x["orders"])>1 for x in A),"of",len(A))
for k in ("sold by hand","not bought"):
    for x in G[k]: print(" ",k,x["day"][5:],x["opened"][11:16],x["label"][6:14],x["bq"],f"live {x['live']:+,.0f} paper {x['pap']:+,.0f} diff {x['live']-x['pap']:+,.0f}")
