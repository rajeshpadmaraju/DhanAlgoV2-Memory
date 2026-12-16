"""
Outer limits on top of every strategy's OWN exits: a stop at -sl and a target at +tg of the buy price; whichever comes first (own exit, stop, target) closes the
whole trade. Judged on every live tick and on the 30-second check, also while a strategy's own limit sell is waiting. Target: filled at its price when the option
trades 0.05 above it. Stop: market sale (the paper engine's market fill). S6 (sold options) is left alone.
"""
import os; os.environ["TZ"]="Asia/Kolkata"
import sys, math
sys.path.insert(0,"/Users/rajesh/Developer/DhanAlgoBackendV2")
from app.modules.strategies import engine as em
C=em.StrategyEngine; L={"sl":None,"tg":None}; HIT={}; _pe,_ev,_rp=C._price_exit,C._evaluate_exits,C._resolve_pending_exit
def hit(t,cur):
    if t.strategy==em.cfg.S6_STRATEGY_ID: return None
    if L["tg"]:
        p=round(math.ceil(round(t.entry_price*(1+L["tg"])/.05,6))*.05,2)
        if cur>=p+.05-1e-9: t.target1=p; HIT[t.id]="T"; return "profit_target_exit"
    if L["sl"] and cur<=t.entry_price*(1-L["sl"]): HIT[t.id]="S"; return "sl_premium"
    return None
def price_exit(self,trade,cur,*a,**k): return hit(trade,cur) or _pe(self,trade,cur,*a,**k)
async def evaluate(self,trade,snap,now):
    p=snap.points.get(trade.strike)
    if p is not None and trade.strategy!=em.cfg.S6_STRATEGY_ID:
        cur=p.ce_ltp if trade.option_type.value=="CE" else p.pe_ltp
        if cur>0:
            r=hit(trade,cur)
            if r: trade.current_price=cur; trade.pending_exit_reason=trade.pending_exit_limit=None; return await self._close(trade,cur,r,snap,full=True)
    return await _ev(self,trade,snap,now)
async def resolve(self,trade,ltp,now_ts,exit_time,bid=0.0):
    r=hit(trade,ltp)
    if r: trade.pending_exit_reason=trade.pending_exit_limit=None; return await self._close(trade,ltp,r,None,full=True,ts=exit_time)
    return await _rp(self,trade,ltp,now_ts,exit_time,bid)
C._price_exit,C._evaluate_exits,C._resolve_pending_exit=price_exit,evaluate,resolve
