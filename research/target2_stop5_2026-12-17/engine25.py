"""
S8, S15, S17 in the real engine with ONE pair of exits for every trade: limit sell at +TG, stop at -ST, nothing else (only the 15:00 close stays).
Entries, pauses, day stop and sizes as built, so a quicker exit frees the strategy for further trades. Used for this week (own ticks) and for five years.
"""
import os; os.environ["TZ"]="Asia/Kolkata"
import sys; sys.path.insert(0,"/Users/rajesh/Documents/GitHub/DhanAlgoV2-Memory/research/s8_v2_2026-12-16")
import math, json, statistics as st
from app.modules.strategies import engine as em
IDS={"S8_ADAPTIVE","S15_HYBRID","S17_STEADY_WALL"}; X={"tg":None,"st":None}; C=em.StrategyEngine; _pe,_ev=C._price_exit,C._evaluate_exits
tp=lambda t:round(math.ceil(round(t.entry_price*(1+X["tg"])/.05,6))*.05,2)
def price_exit(self,trade,cur,*a,**k):
    if X["tg"] is None or trade.strategy not in IDS: return _pe(self,trade,cur,*a,**k)
    if cur>=tp(trade)+.05-1e-9: trade.target1=tp(trade); return "profit_target_exit"
    return "sl_premium" if cur<=trade.entry_price*(1-X["st"]) else None
async def evaluate(self,trade,snap,now):
    if X["tg"] is None or trade.strategy not in IDS: return await _ev(self,trade,snap,now)
    p=snap.points.get(trade.strike)
    if p is not None:
        c=p.ce_ltp if trade.option_type.value=="CE" else p.pe_ltp
        if c>0: trade.current_price=c
    cur=trade.current_price or trade.entry_price
    if trade.pending_exit_reason: return await self._resolve_pending_exit(trade,cur,em._ts(snap.ts),snap.ts,self._bid_for(trade,snap))
    why=self._price_exit(trade,cur)
    if why is None and now.hour*60+now.minute>=em.cfg.params_for(trade.strategy).hard_exit_minute: why="time_exit"
    return await self._close(trade,cur,why,snap,full=True) if why else False
C._price_exit=price_exit; C._evaluate_exits=evaluate
