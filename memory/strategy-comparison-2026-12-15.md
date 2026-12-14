# Do V4/S8 and V2/V3/V5 move opposite ways? (15 Dec 2026)

User's observation after 14 Dec: "when S8 and V4 perform well, V2 and others do not, and the reverse". Checked on the 10 recorded days (replay, 10 lots, day stop ₹1,000/lot): research/compare_2026-12-15 (compare.py, compare2.py, results*.txt).

- Totals: S8 +111.8k, V3 +94.3k, V4 +86.6k, S7 +86.5k (2 expiry days), V2 +38.4k, S6 +32.1k, V5 +9.9k, S4 +3.3k (1 trade), S3 −2.3k (3 trades), S1 −18.4k, S2 no trade.
- Same direction on 6 of 10 days (3, 4, 7 Dec both up; 9, 10 Dec both down; 1 Dec). Opposite on 4: 2 Dec, 8 Dec (expiry), 11 Dec, 14 Dec. So not opposites in general; the last two days happened to be the two clearest opposite days.
- Daily correlation (8 non-expiry days): V2-V3 +0.91, V2-V5 +0.95, V4-S8 +0.86, V2-V4 +0.40, V2-S8 −0.05, V3-S8 +0.14. Two families: {V2, V3, V5} and {V4, S8}; between them weak to none.
- Why: V2 vs V4 shared 17 trades (identical, +76.8k each). The rest differ: V2-only 39 trades −38.4k, V4-only 19 trades +9.8k. The filters remove more losers than winners over the period, but not every day (2 Dec: V2-only +16.4k; 14 Dec +7.8k).
- 11 Dec was made opposite by the day stop: V2 lost 3 early trades (−15.5k), was stopped, and missed the 12:33 trade (+24k). Without the day stop V2 ends 11 Dec at +17.2k, the same side as V4/S8. 14 Dec is a real divergence (V4/S8 lose with or without the stop; V2 was in its pause at the 10:37 loser and later bought PEs).
- A−B (filtered minus unfiltered) against NIFTY's 10:30-14:00 range: correlation +0.76 on 8 days, mostly from 11 Dec (range 267). Tentative: filtered versions gain most on big-move days, give up small wins on small-range days.
- Half size each (5 + 5 lots): V3 + S8 +103.0k with worst day −6.3k; S8 alone +111.8k / −10.1k; V3 alone +94.3k / −15.2k; V4 + S8 +99.2k / −10.1k (no smoothing: same family). In-sample; not proposed for live.
