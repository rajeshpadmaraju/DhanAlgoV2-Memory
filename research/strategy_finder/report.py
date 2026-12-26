"""Writes memory/<idea>-finder-2026-12.md from results-<idea>.json (made by find, check and recorded)."""
import json, os
import finder as F

L = lambda v: f"{'+' if v >= 0 else '−'}₹{abs(v) / 1e5:.2f} lakh" if abs(v) >= 1e5 else f"{'+' if v >= 0 else '−'}₹{abs(v):,.0f}"   # noqa: E731


def main(idea):
    r = json.load(open(f"{F.HERE}/results-{idea.NAME}.json"))
    fin = r["finalists"]
    count = {v: sum(x["verdict"] == v for x in fin) for v in ("PASS", "WATCH", "FAIL")}
    best = max(x["y2025"]["t"] for x in fin)
    word, title = getattr(idea, "WORD", "bands"), getattr(idea, "TITLE", idea.NAME.capitalize())
    o = [f"""---
name: {idea.NAME}-finder-2026-12
description: Strategy finder on {idea.NAME} rules, found on 2025, checked on 2026 — {count['PASS']} pass, {count['WATCH']} watch, {count['FAIL']} fail
metadata:
  type: research
---

# {title} rules: what the strategy finder found

**{'Something passed: see the table.' if count['PASS'] else 'Nothing passed.'}** {count['PASS']} PASS, {count['WATCH']} WATCH, {count['FAIL']} FAIL. All amounts: 10 lots, after charges and 0.5% slippage per fill.

- {r['combinations']:,} combinations were tried on 2025 ({r['days_2025']} days); {r['with_40']:,} had 40 or more trades.
- {r['profitable']} of those made money, {r['t2']} reached t 2.
- **Luck check:** the best real rule has t {max(best, r['best_buy'], r['best_sell']):.2f}. The same search on shuffled days finds {r['luck_median']:.2f} on a typical run, and the bar is {r['luck_bar']:.2f} ({r['shuffles']} runs).

## The finalists

| # | Rule | 2025 | 2026 Jan-Nov | Verdict |
|---|---|---|---|---|"""]
    for i, x in enumerate(fin, 1):
        a, b = x["y2025"], x["y2026"]
        o.append(f"| {i} | {x['rule']} | {L(a['net'])}, {a['n']} trades, t {a['t']:.2f} | {L(b['net'])}, {b['n']} trades, t {b['t']:.2f} | **{x['verdict']}** |")
    o.append("\n## Why each one missed\n")
    for i, x in enumerate(fin, 1):
        a, b = [k for k, v in x["conditions"].items() if not v], [k for k, v in x["conditions_2026"].items() if not v]
        o.append(f"{i}. 2025: {', '.join(a) or 'nothing missed'}. 2026: {'made a loss' + ('; ' if b else '') if x['y2026']['net'] <= 0 else ''}{', '.join(b) or ('' if x['y2026']['net'] <= 0 else 'nothing missed')}."
                 + "".join(f" Note: {s}." for s in x["seen_2026"]))
    o.append("""
## More numbers

| # | Without best 5 days, 2025 / 2026 | Double slippage 2026 | Worst day 2025 / 2026 | Deepest fall 2025 / 2026 | Average trade 2025 / 2026 | Same without the {word} |
|---|---|---|---|---|---|---|""".replace("{word}", word))
    for i, x in enumerate(fin, 1):
        a, b = x["y2025"], x["y2026"]
        o.append(f"| {i} | {L(a['without_best5'])} / {L(b['without_best5'])} | {L(x['double_slippage_2026'])} | {L(a['worst_day'])} / {L(b['worst_day'])} | {L(-a['fall'])} / {L(-b['fall'])} "
                 f"| {L(a['per_trade'])} / {L(b['per_trade'])} | {L(x['control_2025']['per_trade'])} / {L(x['control_2026']['per_trade'])} |")
    o.append("\n## Month by month (₹ thousand)\n\n| # | Year | " + " | ".join("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()) + " |\n|---|---|" + "---|" * 12)
    for i, x in enumerate(fin, 1):
        for y in ("2025", "2026"):
            m = x["y" + y]["months"]
            o.append(f"| {i} | {y} | " + " | ".join(f"{m[k] / 1000:+.0f}" if (k := f"{y}-{n:02d}") in m else "–" for n in range(1, 13)) + " |")
    o.append("\n## By signal, 2025 (combinations with 40+ trades)\n\n| Signal | Tried | Profitable | Average trade | Average trade without a partner |\n|---|---|---|---|---|")
    for s, v in r["by_signal"].items():
        o.append(f"| {s}{' (selling)' if s in idea.SELL else ''} | {v['tried']} | {v['profitable']} | {L(v['average'])} | {L(v['alone'])} |")
    o.append(f"\nBest t among buying rules {r['best_buy']:.2f} (shuffled bar {r['luck_buy']:.2f}), among selling rules {r['best_sell']:.2f} (shuffled bar {r['luck_sell']:.2f}).")
    if "recorded_days" in r:
        a, b = r.get("recorded_span", ["2026-12-03", "2026-12-21"])
        span = f"{int(a[8:])}-{int(b[8:])} Dec 2026"
        o.append(f"\n## Our recorded days ({span}, {r['recorded_days']} days, real bid/ask)\n\nA check of the fills, too few trades to prove anything.\n\n| # | Trades | Net | To 15 Dec: recorded | To 15 Dec: 1-minute history |\n|---|---|---|---|---|")
        for i, x in enumerate(fin, 1):
            c = x["recorded"]
            o.append(f"| {i} | {c['n']} | {L(c['net'])} | {c['same_days_recorded'][0]} trades, {L(c['same_days_recorded'][1])} | {c['same_days_history'][0]} trades, {L(c['same_days_history'][1])} |")
    notes = f"{F.HERE}/notes-{idea.NAME}.md"
    if os.path.exists(notes):
        o.append("\n" + open(notes).read().strip())
    path = os.path.join(os.path.dirname(os.path.dirname(F.HERE)), "memory", f"{idea.NAME}-finder-2026-12.md")
    open(path, "w").write("\n".join(o) + "\n")
    print("written:", path)
