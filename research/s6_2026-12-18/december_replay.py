import os,sys,asyncio,json,pickle,collections
os.environ["TZ"]="Asia/Kolkata"
B="/Users/rajesh/Developer/DhanAlgoBackendV2"; os.chdir(B); sys.path.insert(0,B)
import logging; logging.disable(logging.CRITICAL)
from pathlib import Path
from app.modules.strategies import replay as rp, config as cfg
cfg.TRADE_LOTS_OVERRIDE=10; cfg.ENFORCE_STRATEGY_LIMITS=False
DAYS=["2026-12-%02d"%d for d in (1,2,3,4,7,8,9,10,11,14,15,16,17)]
def path(d):
    p=Path(f"data/server/recordings/snapshots-{d}.jsonl"); return p if p.exists() else Path(f"data/recordings/snapshots-{d}.jsonl")
if __name__=="__main__":
    tot=0
    for d in DAYS:
        snaps,vix=rp.load_recording(path(d))
        if not vix:
            c=Path(f"data/replay_cache/{d}-21-1m.json"); vix=[(b["start"]+60,b["close"]) for b in json.loads(c.read_text())] if c.exists() else []
        r=asyncio.run(rp.run_replay(snaps,rp.candles_from_snapshots(snaps),vix,["S6_IC_STRANGLE"]))
        v=[x for _,x in vix]
        print(f"\n{d} n={len(snaps)} {snaps[0].ts[11:19]}-{snaps[-1].ts[11:19]} exp={snaps[0].expiry} spot {snaps[0].spot} -> {snaps[-1].spot} lo {min(s.spot for s in snaps)} hi {max(s.spot for s in snaps)} vix {v[0] if v else None}->{v[-1] if v else None}")
        for t in r.closed+r.open_trades:
            print("  ",t.entry_time[11:19],t.signal_type,t.lots,t.quantity,"CE",t.short_ce_strike,t.short_ce_entry_ltp,"PE",t.short_pe_strike,t.short_pe_entry_ltp,"wings",t.long_ce_strike,t.long_pe_strike,"cr",t.entry_price,"->",t.exit_price,(t.exit_time or "")[11:19],t.exit_reason,"spot",t.spot_at_entry,"vix",t.vix_at_entry,t.vix_at_exit,"gross",t.gross_pnl,"ch",round(t.charges,2),"net",round(t.net_pnl,2),"peak",t.peak_pnl_rupees); tot+=t.net_pnl
        import re
        c=collections.Counter(re.sub(r"-?\d+\.\d+","#",s["reason"]) for s in r.signals if s["state"]=="rejected"); print("   rej",c.most_common(6))
    print("TOTAL",tot)
