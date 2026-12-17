from y26 import *
hist.HIST=HERE+"/h16"; hist.CACHE=HERE+"/c16"; hist.DAYS.append("2026-12-16"); hist.EXP["2026-12-16"]="2026-12-22"
import statistics as S
RV={"2026-12-02":("10:51:54",26100,25100,109.91,"14:30:08",91.15,12194,None),"2026-12-03":("10:00:24",26100,25250,88.19,"14:30:25",77.55,6916,6688.81),"2026-12-04":("10:02:45",26050,25300,86.02,"14:30:13",61.44,15977,15757.23),
"2026-12-09":("10:00:28",26450,25550,95.62,"14:30:17",81.30,9308,9070.44),"2026-12-10":("10:04:34",26300,25550,85.20,"14:30:21",90.39,-3373.5,-3600.72),"2026-12-11":("10:00:00",26100,25400,79.64,"14:30:05",86.23,-4283.5,-4502.56),"2026-12-16":("10:00:10",26200,25350,92.09,"14:30:16",85.47,4303,4068.62)}
V={}
for t,c in json.load(open(HERE+"/vix_dec.json")): V.setdefault(d.datetime.fromtimestamp(t,IST).date().isoformat(),[]).append((to_chart_epoch(t)+60,c))
def rec(x):
    f=f"data/server/recordings/snapshots-{x}.jsonl"; f=f if os.path.exists(f) else f"data/recordings/snapshots-{x}.jsonl"; return rp.load_recording(rp.Path(f))
tot=[0,0]
for x in ["2026-12-%02d"%i for i in(1,2,3,4,7,8,9,10,11,14,15,16)]:
    rs,rv=rec(x); hs=load(x)[0]; vx=V[x]
    if x in("2026-12-01","2026-12-02"): vx=[v for v in vx if v[0]>=rs[0].epoch]     # the recorder started late on these days
    if x=="2026-12-02": vx=[v for v in vx if v[0]>=rs[0].epoch]
    _,i,o=go((x,vx,[(.5,.015)])); T=o[(.5,.015)][0]; p=RV.get(x)
    print(f"\n{x} test:",[(r['e'],r['ce'],r['pe'],r['cr'],r['x'],r['xp'],round(r['net'])) for r in T],"| paper:",p, "| test rejects",o[(.5,.015)][2])
    com=[]; sp=[]; H={s.ts[11:16]:s for s in hs if s.ts[17:19]=="00"}
    for s in rs:        # recording within 8 s of a minute end vs history minute close
        if s.ts[17:19] in("00","01","02","03","04","05"):
            h=H.get(s.ts[11:16]); 
            if h:
                sp.append(h.spot-s.spot)
                for k in s.points:
                    if k in h.points and 10<=s.points[k].ce_ltp<=100 and k>s.spot: com.append((h.points[k].ce_ltp/s.points[k].ce_ltp-1)*100)
                    if k in h.points and 10<=s.points[k].pe_ltp<=100 and k<s.spot: com.append((h.points[k].pe_ltp/s.points[k].pe_ltp-1)*100)
    if com: print(f"   prices same second: {len(com)} pairs, median diff {S.median(com):+.2f}%, median abs {S.median(map(abs,com)):.2f}%; spot median abs {S.median(map(abs,sp)):.2f}")
    if p:
        hh=[fillin(s) for s in hs if "09:59"<=s.ts[11:16]<="10:30" or s.ts[11:16] in("10:51","10:52","14:30")]
        e=min(rs,key=lambda s:abs((d.datetime.fromisoformat(s.ts)-d.datetime.fromisoformat(f"{x}T{p[0]}+05:30")).total_seconds())); q=min(hh,key=lambda s:abs(s.epoch-e.epoch))
        vr=next((v for a,v in reversed(rv) if a<=e.epoch),None) if rv else None; vh=next((v for a,v in reversed(vx) if a<=e.epoch),None)
        f=lambda s:ss.select_short_strikes(ss.strike_rows_from_snap(s),s.spot,s.expiry,d.datetime.fromisoformat(s.ts),"strangle")
        g=lambda z:None if z is None else (z["short_ce_strike"],round(z["short_ce_delta"],3),z["short_ce_ltp"],z["short_pe_strike"],round(z["short_pe_delta"],3),z["short_pe_ltp"],"sum",round(z["short_ce_ltp"]+z["short_pe_ltp"],2))
        print("   at paper entry: rec",e.ts[11:19],e.spot,"vix",vr,g(f(e)),"| hist",q.ts[11:19],q.spot,"vix",vh,g(f(q)))
        c,pe=float(p[1]),float(p[2]); print("   paper strikes: rec",e.points[c].ce_ltp,e.points[pe].pe_ltp,"IV",e.points[c].ce_iv,e.points[pe].pe_iv,"| hist",q.points[c].ce_ltp,q.points[pe].pe_ltp,"IV",q.points[c].ce_iv,q.points[pe].pe_iv)
        z=min(hh,key=lambda s:abs(s.epoch-to_chart_epoch(int(d.datetime.fromisoformat(f"{x}T{p[4]}+05:30").timestamp())))); cr=q.points[c].ce_ltp+q.points[pe].pe_ltp; bb=z.points[c].ce_ltp+z.points[pe].pe_ltp
        ent=sum(cc.simulated_sell_price(a,b) for a,b in((q.points[c].ce_ltp,q.points[c].ce_ask),(q.points[pe].pe_ltp,q.points[pe].pe_ask))); ex=sum(cc.simulated_buy_price(a,b) for a,b in((z.points[c].ce_ltp,z.points[c].ce_ask),(z.points[pe].pe_ltp,z.points[pe].pe_ask)))
        print("   PAPER TRADE repriced with history: credit",round(ent,2),"exit",round(ex,2),"gross",round((ent-ex)*650),"vs paper gross",p[6]); tot[0]+=(ent-ex)*650; tot[1]+=p[6]
print("\nrepriced sum",tot)
