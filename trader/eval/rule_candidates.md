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

## 2026-12-19 — weekly update (32 trades, 11-30 → 12-18; all trades: 44% stop-out, +0.12R, +$41.46)

### Candidate 1 (update): no new entries before 10:00 ET — still the clearest pattern, now just under the bar
- **Evidence now:** n = 16 (7 more this week: AMD/SPY 12-14, AMD/GVAI/MB 12-17, TSLA/SPY 12-18); stop-out **62%**, win 31%, avg **−0.29R**, total **−$257.55**.
  Entries after 10:00 ET: n = 16, stop-out 25%, avg +0.53R, +$299.01.
  Strictly, 62% / −0.29R is a hair under the formal bar (≥ 65% or ≤ −0.3) — it was −0.30R last week. The gap to later entries (+0.53R) is still large.
- **What the last trades would have looked like:** remove the 16 → since 11-30 **+$299.01 instead of +$41.46**; this week **+$3.65 instead of −$144.99** (avoids AMD −101.89, SPY −14.80, GVAI −170.10, MB −43.52, TSLA −22.50; loses AMD +177.27 and SPY +26.90 unless they re-triggered later).
- **Caution unchanged:** later re-entries were not simulated; a 2-week trial is the sensible test.

### Tested and rejected: "skip when the market is red at entry"
- The hindsight tag weak-market (SPY down on the day) has n = 10, 50% stopped, −0.43R, which passes the bar.
- But the version you can actually use — SPY below its day open at the moment of entry — is **better, not worse**: n = 9, 22% stopped, +0.21R (vs SPY above open: n = 23, 52% stopped, +0.08R). No rule proposed.

### Process fix (not a statistical candidate — a rule-compliance gap)
- **Re-check reward:risk from the live price right before placing.** AAPL 12-18 was signalled at 333.27 (R:R 2.0) but bought 31 min later at 335.53 (R:R 0.86, below the 1.0 rule). TSLA 12-10 filled at R:R 0.999. Proposed: if (target − last price) / (last price − stop) < min_reward_risk, skip. On past trades it would have skipped AAPL 12-18 (+$27.20).

## Watching (fewer than 8 trades)
- **Stop slippage on thin names:** n = 3, all stopped, −1.26R (GVAI −$170 on a $100 risk). Possible rule: skip stocks with no IEX bars / very low volume.
- **Stale / day-old movers:** n = 5, 60% stopped, −0.64R, −$292.18. Possible rule: use movers only if the list is from today's pre-market.
- **Time Machine n/a (no history):** n = 6, 50% stopped, −0.49R, −$265.67 (overlaps the mover picks).
- **ETF (QQQ/SPY):** n = 7, 57% stopped; +0.51R only because of one +5.22R SPY trade (−0.27R without it).
- **Tight stops (< 0.5%):** n = 6, 67% stopped; −0.55R without the same SPY trade.
- **Time Machine "take":** n = 1 (+5.22R). Cannot be judged.
