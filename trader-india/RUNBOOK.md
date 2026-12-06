# India intraday paper-trading runbook (Nikhil): PAPER ONLY
Folder: <repo root>/trader-india (cloud; see CLOUD.md; run every command from here). Pack: ../india-day-trader-skill/.
Config: trader-in/config.json (₹1,00,000; max loss ₹1,000/trade; daily stop ₹3,000; max 3 trades; entries 09:30-14:45 IST).
Universe: NIFTY 50 (trader-in/universe.txt; all 50 are F&O/CAS stocks: flat by 15:00, square-off 15:12).
Broker: none. Paper fills are simulated locally by paper.py at the latest Yahoo price. Never call any broker tool.
Logs: trader-india/trade_log.csv (one row per trade or skipped signal). Nikhil approved automatic PAPER entries and exits
within these rules on 2026-12-01 (no per-trade yes).

## ENTRY CHECK (every 30 min from 2026-12-07, 09:40 to 14:40 IST)
1. `python3 paper.py check` (exits: stop / target / flat-by on open positions), then `python3 paper.py status`.
2. If status says ENTRIES: STOP, or the time is after 14:45, do no new entries: go to step 5.
3. Scan: `python3 ../india-day-trader-skill/india-scanner/scan.py orb --show 50 | grep " over"`
   Candidates = scan hits NOT in status's "seen" list, oldest signal first.
   Quick filter (no pipeline): `python3 ../india-day-trader-skill/india-entry/entry.py watchlist | grep triggered`;
   drop any whose VS LEVEL is negative (price back under the range high = failed breakout): log it with
   `python3 paper.py skip SYM "failed breakout: last X below level Y"` so it is not retried.
4. For each remaining candidate, ONE AT A TIME, while trades are left today: `bash pipeline.sh SYM`
   and act on its RESULT before running the next symbol (the next run overwrites plan/orders/prices).
   If Yahoo answers 429, wait ~30 s and retry once; otherwise leave it for the next check.
   - RESULT: PASS -> `python3 paper.py open SYM` (fills at the latest price; logs Time Machine fields + verdict).
   - RESULT: BLOCK / NOORDER -> `python3 paper.py skip SYM "<reason>"`.
   Late signals are fine to try: size.py and check.py re-measure risk and reward:risk at the latest price,
   so a move that already ran (R:R < 1, or price above target) becomes NOORDER by itself.
5. Post a 3-5 line update to Nikhil (SendUserMessage). A short table only when a trade opens or closes.

## CLOSE-OUT (15:05 IST)
`python3 paper.py check` (flat-by 15:00 closes everything), then `python3 paper.py closeall` as a safety net.

## DAY SUMMARY (right after close-out)
`python3 paper.py summary` -> short table + 3 bullets: trades, win rate, net ₹ and % of ₹1,00,000, TM take vs skip.

## TIME MACHINE EXPERIMENT (same as US)
Not a filter: trade every risk-PASS setup. paper.py fills tm_* columns and
tm_verdict = "take" if tm_avg_R >= 0 and hist_avg_R >= 0 (gross), else "skip". Net-of-charges R is logged too.

## PAPER-FILL RULES (paper.py)
- Entry fill = latest Yahoo price (free, can lag) at the check. Never enter if price <= stop.
- Exits use 5-min bars that start after the fill: stop hit -> stop price (or the bar open if it gapped below);
  target hit -> target (or bar open if gapped above); both in one bar -> stop (conservative); 15:00 -> last price.
- Charges: Time Machine's round-trip estimate (Zerodha list), scaled to the shares; net P&L = gross - charges.
- Trades and daily loss are counted from trade_log.csv (state/broker.json is not used in paper mode).

## USAGE SAVING (same spirit as US)
1. Print only key lines (pipeline.sh already does). No web searches. No Alpaca tools.
2. Once 3 trades are used or ENTRIES: STOP, switch to exit-only checks every 30 min (`paper.py check` + status)
   until the 15:05 close-out. Exits stay accurate: paper.py replays every 5-min bar since the fill.
3. Updates: 3-5 lines when nothing happens.

## KNOWN LIMITS
- Yahoo data is delayed/free; real fills would differ. www.nseindia.com blocks scripts (403), but the pack
  only needs nsearchives.nseindia.com (works) and Yahoo.
- With 10-min checks, a stop/target is still evaluated bar by bar afterwards, so exits are not missed, only reported late.

## DAILY SCHEDULE (added 2026-12-02, Nikhil)
The scheduled task "India paper trading – daily" fires hourly 09:25-14:25 IST on weekdays (recovery if the Mac was off).
GUARD first: `python3 ../india-day-trader-skill/india-alerts/alerts.py clock` -> NSE closed today (holiday/weekend) or after 15:05:
one line, stop. Then read the last lines of run_log.csv:
- today has "setup OK" and the latest line is < 40 min old -> another run is active: one line "already running", stop.
- setup done but latest line >= 40 min old during market hours -> RESUME: log "resume OK", run an ENTRY CHECK now
  (it chains the rest); make sure a 15:05 close-out is booked (book it if not).
- no setup today -> SETUP: `paper.py status` (no open positions expected), log "setup OK", book the 15:05 close-out,
  and book the first entry check at 09:40 (or now+1 min if later).
CHAIN: each entry check, at its end, books the next one with send_later: +30 min while ENTRIES OK and before 14:45,
+30 min once ENTRIES STOP or after 14:45, never later than 14:50.

## RUN LOG (added 2026-12-02, Nikhil)
Every scheduled run (setup, resume, each check, close-out, summary) appends ONE line to trader-india/run_log.csv:
time_ist,step,status,detail  — status = OK | SKIPPED | NO_MAC | ERROR; detail = short reason or "open SYMBOL"/"close SYMBOL".
Example: echo "$(TZ=Asia/Kolkata date '+%F %H:%M'),check,OK,open TRENT" >> run_log.csv
The evaluator (eval/EVALUATOR.md) uses it to spot missed or late runs.
