# India paper-trading setup — handoff for a fresh chat (written 2026-12-01)
Nikhil: prefers short, direct answers; explain approach/options BEFORE writing code; simple words.

## Context from the US setup (see trader/RUNBOOK.md for the proven pattern)
- US pack (day-trader-skill) runs on paper via Alpaca, auto orders within rules, 15-min checks, logs in trader/.
- Rules used: 1% max loss/trade, 3% daily stop, max 3 trades/day, 75% position cap, no margin/short/options,
  Time Machine logged as an experiment (not a filter), stale-signal + fill-slippage guards, usage-saving rules.
- Night 1 (2026-11-30): SMMT +218.16, QQQ -29.83, NVDA +91.77 => +2.80% of $10k.

## India pack checked (india-day-trader-skill/)
- 11 skills: india-scanner, -news, -entry, -exit, -timemachine, -budget, -risk, -broker, -alerts, -analyst, -insiders.
- Tests: 364 of 365 pass; the 1 error is a __pycache__ folder tripping test_repo (harmless).
- Data reachable from the Mac sandbox: Yahoo (.NS) 200, nsearchives.nseindia.com 200, news.google.com OK.
  www.nseindia.com returns 403 from Akamai (NSE anti-bot) — check whether the pack copes (cookies) at setup.
- Broker skill = Zerodha Kite MCP; paper mode = simulated fills recorded locally (Zerodha has no paper account).
  Nikhil uses INDmoney; real-money later could use the INDstocks API (Indian stocks, Rs 5/order, static IP + TOTP).

## Open decisions for Nikhil (ask before building)
1. Market hours 09:15-15:30 IST = office hours, on the office laptop. OK to run then?
2. Paper capital in rupees (e.g. Rs 1,00,000?) and limits: 1% per trade / 3% per day / max 3 trades?
3. Watchlist: NIFTY 50 only, or NIFTY 500?
4. Exits: no server-side bracket in paper mode, so stops/targets depend on the Mac checks (every 5-15 min).
5. Keep the Time Machine experiment (log verdict per trade)?

## Plan once decided
trader-india/config.json (from india-budget/config.example.json) -> trader-india/RUNBOOK.md (copy US structure,
IST times, local paper fills, check stop/target on every run) -> schedule checks -> run.
