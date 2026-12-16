# Scalping with a short stop and a short target (17 Dec 2026): no version works

User: "instead of very big targets and stop loss I want to try scalping: short stop loss, short target, like 1:2 ... can we design any such strategies?" Tested on 2022 – 15 Dec 2026 (1-minute option bars, at-the-money, 10 lots, all costs; found on 2022–2024, one final look at 2025–2026). Code: research/scalp_2026-12-17.

**Without a signal (80,195 trades per size, buy every 10 minutes):** every size loses ₹480–630 per trade. Stop/target → target hit, average: 3/6% 29%, −517 · 5/5% 42%, −589 · 5/10% 24%, −584 · 10/3% 66%, −610 · 10/5% 53%, −615 · 10/20% 13%, −580. A small target is hit often only when the stop is bigger, and then one loss eats several wins. 1:2 at 5/10% needs 38% of the decided trades, gets 28%.

**Why:** costs are about ₹550–600 per round trip at 10 lots = 1.8 NIFTY points (0.7 on expiry days). The best single measurement (fresh put minus call OI over 3 minutes, t +5.0, right in 2022, 2023 and 2024) is worth 0.5 points in 5 minutes, 1.3 in 15. All 48 measurements together, learned on 2022–23, gave on 2024: top 5% of moments +1.3 (5 min), +1.5 (10), +2.2 (15), +3.3 points (30 min); 1:2 scalps there still −250 to −600.

**16 readable rules × 9 exits × 6 markets (2022–2024):** no version with a short stop AND a short target made money. The same entry improves steadily as the exit gets looser (fresh OI: 3/6% −390, 5/10% −413, 10/20% −265, 10% stop and no target −43). Two expiry-morning versions were positive in all three years and failed the final look: A fade of a 15-minute extreme +811 → −42 per trade; B trend + OI + pullback, 10/10% +172 → −847.

**Bars are fair:** on 10 recorded days with every tick and real bid/ask: 5/10% −735 on ticks, −734 on bars; 3/6% −620 / −613.

Worth keeping: fresh OI (puts added minus calls near the money, 3 and 15 minutes) does carry information, in the direction of put writing, and is not stamped early (it follows NIFTY by 1–3 minutes). Too weak for scalps; a possible input for slower trades.
