# Rule candidates — US paper trading
Suggestions only. The evaluator never changes rules; Nikhil decides, and the main chat adds approved rules to trader/RUNBOOK.md.
Bar for a candidate: at least 8 trades AND stop-out rate ≥ 65% or avg R ≤ −0.3 (all trades: 40% stop-out, +0.10R).

## 2026-12-12 — Candidate 1: no new entries before 10:00 ET
- **Pattern:** entries at the first check (filled 9:50–10:00 ET, 1–3 min after the 9:45/9:50 signal bar).
- **Evidence:** n = 9 (AMD 12-01, META 12-01, AMD 12-02, QQQ 12-02, MSFT 12-08, QQQ 12-08, NUS 12-10, TSLA 12-10, AMD 12-11); stop-out **67%**, win 33%, avg **−0.30R**, total **−$108.91**.
  The same trades, seen as "filled ≤ 3 min after the signal": n = 13, stop-out 62%, avg −0.34R, −$242.07.
  Entries after 10:00 ET: n = 11, stop-out 18%, avg +0.44R, +$295.36.
- **Proposed rule:** change `no_entries_before` from 09:45 to **10:00** (the 9:50 check only records signals; the 10:20 check may take them if price is still above the breakout level and the risk/R:R checks pass).
- **What the last trades would have looked like:** the 9 trades are removed → total since 11-30 **+$295.36 instead of +$186.45**; this week −$41.13 instead of −$242.75 (avoids MSFT −98.61, QQQ −17.00, TSLA −29.64, AMD −85.37; loses NUS +29.00). Cost: the two 12-01 winners (AMD +141.68, META +69.86) would have been missed unless they re-triggered later.
- **Caution:** 9 trades over 2 weeks, mostly in a choppy, falling market. A later re-entry of the same names was not simulated. Worth a 2-week trial rather than a permanent change.

## Watching (fewer than 8 trades — small samples mislead)
- **ETF (QQQ/SPY) breakouts:** n = 4, 75% stopped, −0.50R (3 of 4 were 9:50 entries — overlaps Candidate 1).
- **Weak-market days (SPY down):** n = 7 tagged, 43% stopped, −0.35R.
- **Tight stops (< 0.5% away):** n = 3, 100% stopped, −1.02R.
- **Stale / day-old mover picks:** n = 3, 33% stopped, −0.15R (ELRY −109, NUS +29, MBX +1.48).
- **Time Machine "skip":** n = 16, +0.14R — not worse than average; "take" has 0 trades, so the filter cannot be judged yet.
