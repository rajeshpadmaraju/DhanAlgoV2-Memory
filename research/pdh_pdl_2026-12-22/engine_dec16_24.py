"""The built A strategies through the real engine on 16-24 Dec 2026 (engine_history.py, same method), run 26 Dec."""
import os, pickle
from concurrent.futures import ProcessPoolExecutor
import engine_history as eh

if __name__ == "__main__":
    os.environ["R_UNLOCK_2026"] = "1"
    from bench import ALL, build
    days = [x for x in ALL if "2026-12-16" <= x <= "2026-12-24"]
    for x in days:
        build(x)
    trades, skipped = [], {}
    with ProcessPoolExecutor(4, initializer=eh._init) as ex:
        for x, r in ex.map(eh.run_day, days):
            if isinstance(r, str):
                skipped[x] = r
            else:
                trades += r
    pickle.dump(trades, open(os.path.join(eh.HERE, "engine_dec16_24_trades.pkl"), "wb"))
    print(days, skipped, len(trades))
    r = 0
    for t in sorted((t for t in trades if t["s"] == "A4_OPPOSITE_V6"), key=lambda t: (t["day"], t["entry"])):
        r += t["net"]
        print(t["day"], t["sig"], t["typ"], t["strike"], t["entry"], t["exit"], t["p_in"], t["p_out"], round(t["net"]), round(r), t["reason"], t["lots"])
