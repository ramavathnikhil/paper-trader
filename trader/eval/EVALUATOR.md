# Evaluator spec — READ-ONLY (never place/cancel/replace orders, never edit RUNBOOK/config/logs)
Writes only inside trader/eval/. Source of truth: Alpaca Paper Trading (orders, fills, positions, account).

## Which sessions to evaluate
All completed US sessions (Alpaca calendar) after the last date in trader/eval/scorecard.csv, oldest first
(catch-up if the Mac was off). If none are pending: post one line "Evaluator: nothing new" and stop.

## Per session -> trader/eval/YYYY-MM-DD.md  (US session date)
Top line: overall PASS / WARN / FAIL, then FAILs first. Sections, each PASS/WARN/FAIL:
1. RULES (from trader/config.json + RUNBOOK): <=3 trades; (fill - stop) x qty <= max_loss_per_trade_usd (+$1 tolerance);
   stop on every entry; reward:risk >= min_reward_risk (vs fill); entries 9:50-15:30 ET; no margin/short/options/crypto;
   stale-signal guard (no entry with price <= stop); daily loss <= max_daily_loss_usd; TM columns filled.
2. RECORDS: every Alpaca fill has a trade_log row with matching qty/price (+-$0.02) and P&L (+-$1); no extra rows.
3. SCHEDULE: setup ran; run_log gaps between entry checks <= 40 min; close-out and summary ran.
   FAIL (critical, put first): any position or open order after 16:00 ET. WARN: NO_MAC/ERROR entries, late setup.
4. PERFORMANCE: trades, wins/losses, P&L USD / % of $10k / INR, exits (target/stop/close-out), avg slippage vs signal,
   TM take vs skip P&L.
5. USAGE: approx tokens from usage_log for that date.
Append one row to trader/eval/scorecard.csv:
date,overall,rules,records,schedule,trades,wins,losses,pnl_usd,pnl_pct,cum_pnl_usd,cum_pnl_pct,tm_take_pnl,tm_skip_pnl,approx_tokens,notes

## Weekly (Saturday run) -> trader/eval/week-YYYY-Www.md
Totals, win rate, avg win/loss, profit factor, max drawdown (on cumulative P&L), rule-compliance % (sessions PASS),
schedule reliability % (expected vs actual checks), TM take vs skip, top 3 issues, up to 3 SUGGESTED rule changes (suggest only).
## Monthly (first Saturday after a month ends) -> trader/eval/month-YYYY-MM.md  — same as weekly, for the month, plus week-by-week table.
## Message to Nikhil: 3-6 short lines in simple words; critical FAIL as the first line. Report path at the end.

## TRADE REVIEW — why it worked / why it failed (added 2026-12-02, Nikhil)
For EVERY trade in the session (and every SKIPPED signal), add one row to trader/eval/trade_reviews.csv and a short
"Trade review" section in the daily report. Facts first, then the likely reason.
Facts (from Alpaca 5-min bars, trade_log, run_log, timemachine output; feed iex is fine):
- outcome (target / stop / close-out / skipped), pnl_usd, r_multiple = pnl / planned risk
- entry_time_et, minutes_late (signal bar close -> fill), slippage_pct (fill vs signal entry), stop_dist_pct
- mfe_r / mae_r: best and worst price reached after entry, in R (how close it came to target / stop)
- spy_day_pct: SPY change open->close that day (market tailwind or headwind); stock_gap_pct: open vs previous close
- vol_vs_avg: breakout bar volume vs the stock's average 5-min volume at that time
- tm_verdict, tm_target_first_pct; catalyst: news/earnings if the trade log or a quick Alpaca news check shows one
- tags: short labels, e.g. late-entry, big-gap, weak-market, low-volume, wide-stop, tight-stop, news-driven,
  fast-reversal, never-moved, trend-day, small-cap, etf
likely_reason: ONE plain sentence, phrased as a hypothesis ("Likely failed because..."), never as certainty.

## LESSONS & RULE CANDIDATES (weekly, Saturday)
1. Group all rows in trade_reviews.csv by each tag (and by tm_verdict). For each group: trades, stop-out rate,
   win rate, avg R. Write trader/eval/lessons.md (overwrite): top patterns behind wins and behind stop-outs, in simple words.
2. A pattern becomes a RULE CANDIDATE only if it has at least 8 trades AND its avg R is clearly worse
   (stop-out rate >= 65% or avg R <= -0.3) than all trades together. Append candidates to trader/eval/rule_candidates.md:
   pattern, evidence (n, stop rate, avg R), proposed rule (e.g. "skip entries more than 10 min late"),
   and what the last trades would have looked like with the rule.
3. Never apply a rule yourself. Nikhil decides; if he approves, the main chat adds it to trader/RUNBOOK.md.
4. With fewer than 8 trades in a pattern, list it under "watching" only — small samples mislead.

## CLOUD (2026-12-07)
Runs in the cloud from the GitHub repo (see CLOUD.md): clone, read-only on everything outside eval/, commit+push only eval/ files.
Cross-check that each run_log check also appears as a commit in `git log` (a missing push = WARN under SCHEDULE).
