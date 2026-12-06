# India evaluator spec — READ-ONLY (never open/close/skip trades, never run paper.py open/skip/check/closeall,
# never edit RUNBOOK/config/trade_log/run_log). Writes only inside trader-india/eval/.
Source of truth: trader-india/trade_log.csv + run_log.csv, checked against INDEPENDENT prices from the INDmoney
connector (lookup_ind_keys, then get_indian_stocks_ohlc 5minute) — paper fills are simulated, so the evaluator's job
is to check that the simulation was honest.

## Which sessions to evaluate
All NSE trading days after the last date in eval/scorecard.csv that have trade_log or run_log rows, up to today if
it is after 15:10 IST, oldest first (catch-up if the Mac was off). None pending: one line "India evaluator: nothing new", stop.

## Per session -> eval/YYYY-MM-DD.md
Top line: overall PASS / WARN / FAIL, then FAILs first. Sections, each PASS / WARN / FAIL:
1. RULES (trader-in/config.json + RUNBOOK): <=3 trades; (fill - stop) x shares + charges <= ₹1,000 (+₹10 tolerance);
   stop and target on every trade; reward:risk >= 1 vs the fill; entries 09:30-14:45 IST; long only, NIFTY 50 only;
   no entry with price <= stop or below the range high; daily loss <= ₹3,000; TM columns filled.
2. FILLS vs MARKET (INDmoney 5-min bars): entry price inside that bar's low-high (+-0.1%); a "stop"/"target" exit really
   touched in a bar after the fill; no stop/target touched earlier than the logged exit (missed exit = FAIL);
   flat-by exit vs the 15:00 bar close (WARN if off by > 0.2%). Note Yahoo vs INDmoney gaps of a few paise as WARN, not FAIL.
3. SCHEDULE (run_log.csv): setup by 09:45 (WARN if later); gaps between checks <= 40 min while ENTRIES OK,
   <= 40 min after; close-out and summary ran. FAIL (critical, put first): any row still "open" after 15:10.
   WARN: NO_MAC / ERROR lines; "backfilled" lines.
4. PERFORMANCE: trades, wins/losses, net ₹ and % of ₹1,00,000, exits (target/stop/flat-by), avg entry slippage vs
   signal_entry, TM take vs skip net ₹, skipped/blocked signal count.
Append one row to eval/scorecard.csv (create with header if missing):
date,overall,rules,fills,schedule,trades,wins,losses,net_inr,net_pct,cum_net_inr,cum_pct,tm_take_inr,tm_skip_inr,skipped,notes

## Weekly (Saturday run) -> eval/week-YYYY-Www.md
Totals, win rate, avg win/loss, profit factor, max drawdown (cumulative net ₹), rule-compliance % (sessions PASS),
schedule reliability % (expected vs actual checks), TM take vs skip, top 3 issues, up to 3 SUGGESTED changes (suggest only).
## Monthly (first Saturday after a month ends) -> eval/month-YYYY-MM.md — same as weekly for the month + week-by-week table.
## Message to Nikhil: 3-6 short lines in simple words; critical FAIL first. Report path at the end.

## CLOUD (2026-12-07)
Runs in the cloud from the GitHub repo (see CLOUD.md): clone, read-only on everything outside eval/, commit+push only eval/ files.
Cross-check that each run_log check also appears as a commit in `git log` (a missing push = WARN under SCHEDULE).
