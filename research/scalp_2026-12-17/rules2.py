"""The same rules where costs are small against the move: expiry days (cheap options), and wild days. 2022-2024 only."""
import rules as R; from rules import *
S0=dict(RULES); dte=F["dte"]; u=D["u"]; Y3=(2022,2023,2024)
prem=Y[:,6]
for lab,m in (("EXPIRY DAYS",dte==0),("EXPIRY DAYS until 12:30",(dte==0)&(t<195)),("EXPIRY DAYS after 12:30",(dte==0)&(t>=195)),("DAY BEFORE EXPIRY",dte==1),("WILD MARKET (usual 1-minute move in the top quarter), not expiry",(u>np.quantile(u[yr<=2024],.75))&(dte>0))):
    print(f"\n== {lab}: at-the-money premium about {np.nanmedian(prem[m&(yr<=2024)])/2:.0f}"); print(" "*52+"   ".join(SETS))
    R.RULES.clear(); R.RULES.update({k:np.where(m,v,0) for k,v in S0.items()}); show(Y3)
