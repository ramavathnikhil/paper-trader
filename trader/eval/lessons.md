# Lessons — US paper trades (updated 2026-12-19, 32 trades 11-30 → 12-18)
All trades: 32 | stop-out 44% | win 50% | avg +0.12R | +$41.46.

## What the winners had in common
- **Entered after 10:00 ET, once the move had proved itself.** 16 trades, 25% stopped, 69% wins, avg **+0.53R**, +$299.01. Trades tagged late-entry (filled > 5 min after the signal): 10 trades, 10% stopped, 80% wins, avg **+0.60R**. One warning: chasing too far (AAPL 12-18, 31 min late, +0.68% over the signal) pushed reward:risk below 1.
- **Trend days.** 7 trades, all winners, avg **+2.16R** (AMD 12-17, SPY 12-16, QQQ 12-11 …). Strong-market days (SPY up a lot): 4 trades, 0 stopped, +0.79R.
- **Real news with demand behind it.** news-driven 7 trades, 29% stopped, +0.31R; big-gap 8 trades, +0.54R.

## What the losers had in common
- **First-check entries (filled by 10:00 ET).** 16 trades, **62% stopped**, 31% wins, avg **−0.29R**, −$257.55. Same trades seen as "filled ≤ 3 min after the signal": 21 trades, 57% stopped, −0.02R.
- **Fast reversals / never moved.** fast-reversal 10 trades, all stopped, −1.02R; never-moved 8 trades, 62% stopped, −0.64R. These describe what happened after entry, so they explain losses but are not entry rules.
- **Stop slippage on thin names.** 3 trades, all stopped, avg **−1.26R** (GVAI 12-17 −1.71R, ELRY, AMD). Thin small-caps fill far past the stop.
- **Stale / day-old movers and names the Time Machine can't rate.** stale-mover 5 trades, 60% stopped, −0.64R, −$292.18; TM n/a 6 trades, −0.49R, −$265.67.

## Market direction — a hindsight trap
- The "weak-market" tag (SPY down on the day) looks bad: 10 trades, 50% stopped, −0.43R. But it is only known after the close.
- Tested a version you can see at entry time — **SPY below its open when the trade is placed**: 9 trades, 22% stopped, **+0.21R**; SPY above its open: 23 trades, 52% stopped, +0.08R. So "skip when SPY is red at entry" would NOT have helped. Not a rule candidate.

## Time Machine
- skip 25 trades, 44% stopped, +0.06R (+$277.74); take 1 trade (SPY 12-16, +5.22R); n/a 6 trades, −0.49R. Still no evidence that "skip" is a useful warning; "take" has 1 trade.

## Patterns by tag (n, stop %, win %, avg R)
| Tag | n | Stop % | Win % | Avg R |
|---|---|---|---|---|
| tm: skip | 25 | 44 | 48 | +0.06 |
| late-entry | 10 | 10 | 80 | +0.60 |
| weak-market | 10 | 50 | 40 | −0.43 |
| fast-reversal | 10 | 100 | 0 | −1.02 |
| big-gap | 8 | 25 | 62 | +0.54 |
| never-moved | 8 | 62 | 12 | −0.64 |
| trend-day | 7 | 0 | 100 | +2.16 |
| etf | 7 | 57 | 43 | +0.51 |
| news-driven | 7 | 29 | 71 | +0.31 |
| small-cap | 6 | 50 | 50 | −0.08 |
| tight-stop | 6 | 67 | 33 | +0.41 |
| low-volume | 6 | 50 | 50 | −0.12 |
| tm: n/a | 6 | 50 | 50 | −0.49 |
| stale-mover | 5 | 60 | 40 | −0.64 |
| far-target | 4 | 0 | 75 | +0.29 |
| strong-market | 4 | 0 | 75 | +0.79 |
| wide-stop | 3 | 33 | 33 | −0.35 |
| stop-slippage | 3 | 100 | 0 | −1.26 |
| (all other tags) | ≤3 | | | |

Extra groups (not tags): entry ≤ 10:00 ET n=16, 62% stop, −0.29R; entry after 10:00 ET n=16, 25% stop, +0.53R; SPY below open at entry n=9, 22% stop, +0.21R.
Note: the ETF and tight-stop averages are lifted by one +5.22R SPY trade (12-16); without it ETF is −0.27R and tight-stop −0.55R.
