# Paper against live, trade by trade (16 Dec 2026)

All 43 live signals of 7-15 Dec matched to their paper copy by trade id (research/paper_vs_live_2026-12-16), at the live quantity, before charges.
- Handled by the algo: 33 trades, live −47.7k, paper −73.9k: live +26.2k BETTER. Buys cheaper than paper in 33 of 40 (mean 0.53%), sells higher in 24 of 32 (mean 0.29%); no worsening up to 1,300 qty. One of 33 needed more than one sell order (the T1 partial). So paper's fill assumptions are a little harsh; speed and slippage are not the problem.
- Sold by hand: 7 trades, live +31.1k, paper −12.9k: +44.0k better, but +50.5k came from 3 V2 trades (9-10 Dec); on S8's 4 it cost 6.4k.
- Not bought: 3 trades, all 15 Dec expiry momentum, paper +18.6k missed. 5% limit deployed 16 Dec.
Gaps in live handling: (1) in MANUAL mode (user's sell order waiting) nothing limits the loss: only Telegram warnings; (2) every stop lives on our server, none at Dhan, so a server/network/token failure with an open trade leaves it unprotected (INTRADAY square-off is the only backstop); two sell orders at once are rejected for margin, so an exchange stop has to be cancelled before each algo exit.
Proposed, undecided: a last-resort stop in manual mode (cancel the user's order and sell when the price is 10% below the exit signal); then an exchange-side disaster stop.
