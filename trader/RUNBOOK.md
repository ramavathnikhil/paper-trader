# Nightly paper-trading runbook (Nikhil) — PAPER ONLY
Folder: repo root (cloud; see CLOUD.md — was $HOME/mnt/t on the Mac). Pack: day-trader-skill/. Config: trader/config.json.
Logs: trader/trade_log.csv (trades), trader/usage_log.csv (per-step output size; tokens ~ chars/4).
Broker: Alpaca Paper Trading connector only. If anything suggests a LIVE account, place nothing and tell Nikhil.
Nikhil approved automatic PAPER orders (no per-order yes) within these rules on 2026-11-30.

## ENTRY CHECK (every 30 min from 2026-12-07, 9:50 ET to 15:20 ET)
1. Alpaca: get_clock (market open?), get_all_positions, get_orders(status=all, today). Record any filled exits in trade_log.csv
   (exit_price, exit_reason stop/target, pnl_usd, pnl_pct_of_account = pnl/10000*100, usdinr, pnl_inr).
2. Stop new entries if: after 15:30 ET, 3 trades already today, or realised+open loss today >= $300.
3. Tickers = trader/core_tickers.txt + daily-scan hits + top 5 Alpaca market-mover gainers priced >= $5.
   Run: python3 day-trader-skill/trader-scanner/scan.py orb --watchlist <tickers file> --show 20
4. For each NEW breakout not already traded today: read and follow each SKILL.md in order:
   trader-entry -> trader-exit -> trader-timemachine -> trader-budget -> trader-risk.
5. If trader-risk = PASS: place ONE Alpaca place_stock_order bracket: market entry, time_in_force day, whole shares,
   take_profit_limit_price + stop_loss_stop_price from the plan. Record with ticket.py result and a trade_log.csv row
   (signal_entry, my_fill = Alpaca fill price). BLOCK -> log reason, no order.
6. Append usage_log.csv rows (one per step run). Post a 3-5 line update in plain words.

## CLOSE-OUT (15:50 ET / 2:20 AM IST)
Cancel each open order by id, close each open position with close_position (never close_all/cancel_all). Log exits.

## NIGHT SUMMARY (2:30 AM IST)
From trade_log.csv: trades, win rate, P&L in USD / % / INR. From usage_log.csv: output size per step.
Then run the explain-usage skill for the session's token breakdown.

## CHAIN RULE (scheduling)
Checks 20:20-22:35 IST, close-out 02:20 and summary 02:30 are pre-scheduled. From the 22:35 IST check onward,
at the END of each entry check, schedule the next entry check 15 min later with send_later (same message text),
until the 01:50 IST check, which schedules nothing.

## NOTE (2026-11-30)
ticket.py approve/result need a typed yes per order, which auto mode doesn't have. Do NOT fake a yes.
Record fills with `ticket.py fill` (updates trader/portfolio.json) and count trades/daily loss from trade_log.csv + Alpaca orders.

## TIME MACHINE EXPERIMENT (from 2026-11-30, Nikhil)
The Time Machine is NOT a filter: still trade every risk-PASS setup.
For every trade, fill tm_target_first_pct, tm_stop_first_pct, tm_avg_R, hist_signals, hist_avg_R from the run,
and tm_verdict = "take" if tm_avg_R >= 0 and hist_avg_R >= 0, else "skip".
Night summary: compare P&L of "take" trades vs "skip" trades.

## STALE-SIGNAL GUARD (added 2026-11-30)
Before placing, compare entry.py's "last close" to the plan: if last price <= stop, do NOT place (the breakout already failed);
log it as SKIPPED in trade_log.csv. trader-risk counts trades from broker.json, which auto mode doesn't fill:
count today's trades from trade_log.csv rows with a my_fill.

## FILL-SLIPPAGE GUARD (added 2026-11-30)
After the entry fills, recompute risk = (fill - stop) x shares. If > $100, tighten the stop leg (replace_order_by_id, stop_price = fill - 100/shares, rounded up to the cent). Never widen a stop.

## MAX-TRADES STOP (added 2026-11-30)
Once 3 trades are used for the day, stop chaining entry checks: brackets at Alpaca handle the exits and the 02:20 close-out logs the result. Saves usage.

## USAGE SAVING (added 2026-12-01, Nikhil)
1. Start a FRESH chat each trading night; read only this RUNBOOK + config. Don't carry old conversation.
2. Entry checks: print only the hit lines of scan.py (grep "over"); for the pipeline print only key lines
   (TRIGGERED, last close, Entry/Stop/Target, target first/stop first/Average R/History, Size, PASS/BLOCK).
3. Don't fetch Alpaca bars, movers or docs unless a step needs them. Movers: once, at the first check only.
4. No web searches during the session. USD/INR: one lookup at the night summary.
5. Updates to Nikhil: 3-5 lines when nothing happens; a short table only when a trade opens or closes.
6. Stop entry checks once 3 trades are used, or after a -3% day (brackets + 02:20 close-out handle the rest).
7. Schedule all of the night's checks in one go at setup, a few at a time to avoid the rate limit (no long waits).
8. Night summary: short table + 3 bullets; run the usage report only on Fridays (weekly view).

## RUN LOG (added 2026-12-02, Nikhil)
Every scheduled run (setup, each entry check, close-out, summary) appends ONE line to trader/run_log.csv:
time_ist,time_et,step,status,detail  — status = OK | SKIPPED | NO_MAC | ERROR; detail = short reason or "trade SYMBOL".
The evaluator (trader/eval/EVALUATOR.md) uses this to spot missed or late runs.

## CLOUD MOVE (2026-12-07)
Runs in Claude's cloud from the GitHub repo (CLOUD.md). Entry checks every 30 min (Pro usage), trader model Sonnet.
run_log status NO_MAC no longer applies; use ERROR for clone/push/data failures.
