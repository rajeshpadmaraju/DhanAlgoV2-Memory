import sys,json,time,datetime as d,httpx
from app.config.settings import settings as s
n=d.datetime.now(d.timezone(d.timedelta(hours=5.5)))
if n.weekday()<5 and (8,45)<=(n.hour,n.minute)<=(15,40): sys.exit("market hours")
H={"access-token":s.dhan_access_token,"client-id":s.dhan_client_id,"Content-Type":"application/json"}
a=d.date(2025,1,1); end=d.date(2025,12,31); out=[]
while a<=end:
    b=min(a+d.timedelta(days=60),end); ok=False
    for i in range(4):
        r=httpx.post("https://api.dhan.co/v2/charts/intraday",headers=H,json=dict(securityId="21",exchangeSegment="IDX_I",instrument="INDEX",interval="1",oi=False,fromDate=f"{a} 09:00:00",toDate=f"{b} 15:31:00"),timeout=60)
        if r.status_code==200: ok=True; break
        print(a,r.status_code,r.text[:200],file=sys.stderr); 
        if r.status_code in(401,403): sys.exit(2)
        time.sleep(10)
    v=r.json() if ok else {}; t=v.get("timestamp",[]); print(a,b,len(t),file=sys.stderr); out+=[[int(x),c] for x,c in zip(t,v.get("close",[]))]
    a=b+d.timedelta(days=1); time.sleep(.5)
json.dump(out,sys.stdout)
