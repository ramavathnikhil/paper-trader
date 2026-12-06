#!/usr/bin/env python3
"""India paper broker for Nikhil's NSE paper trial. PAPER ONLY, never talks to a broker.

Run from trader-india/ (the pack's files live in trader-india/trader-in/).

  python3 paper.py status                      # today's trades, P&L, can we enter?
  python3 paper.py open SYMBOL [--note TEXT]   # paper-fill trader-in/orders.json at prices.json last price
  python3 paper.py skip SYMBOL REASON          # log a SKIPPED / BLOCKED signal (not retried today)
  python3 paper.py check                       # stop / target / flat-by on open positions (5-min Yahoo bars)
  python3 paper.py closeall                    # close-out: exit every open position at the last price
  python3 paper.py summary [--date YYYY-MM-DD] # day summary incl. Time Machine take vs skip

Exit rules (simulated, conservative):
  - Only bars that START after the fill time count.
  - Bar low <= stop  -> exit at the stop (or the bar open if it gapped below).
  - Bar high >= target -> exit at the target (or the bar open if it gapped above).
  - Both in one bar -> the stop (we can't know which came first).
  - At/after flat_by (plan) -> exit at the last close.
"""
import csv, json, os, sys, time, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
CAPITAL = 100000.0
TD = "trader-in"
LOG = "trade_log.csv"
UA = "Mozilla/5.0 (compatible; india-day-trader-skill/1.0; +https://github.com/)"  # same as the pack; Yahoo 429s browser UAs
COLS = ["date_ist", "ticker", "setup", "side", "signal_entry", "signal_time", "my_fill", "fill_time",
        "stop", "target", "flat_by", "shares", "exit_price", "exit_time", "exit_reason", "pnl_inr",
        "charges_inr", "net_pnl_inr", "pnl_pct_of_capital", "tm_target_first_pct", "tm_stop_first_pct",
        "tm_avg_R", "tm_avg_R_net", "hist_signals", "hist_avg_R", "tm_verdict", "status", "notes"]


def now():
    return datetime.now(IST)


def today():
    return now().strftime("%Y-%m-%d")


def jload(p):
    with open(p) as fh:
        return json.load(fh)


def rows():
    if not os.path.exists(LOG):
        return []
    with open(LOG, newline="") as fh:
        return list(csv.DictReader(fh))


def save(rs):
    tmp = LOG + ".tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in rs:
            w.writerow({k: r.get(k, "") for k in COLS})
    os.replace(tmp, LOG)


def f(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def bars(sym):
    """Today's 5-min bars for SYM.NS: list of (datetime IST, open, high, low, close)."""
    path = "/v8/finance/chart/%s.NS?range=1d&interval=5m" % urllib.request.quote(sym)
    last = None
    for host in ("query1", "query2", "query1", "query2"):
        try:
            req = urllib.request.Request("https://%s.finance.yahoo.com%s" % (host, path),
                                         headers={"User-Agent": UA, "Accept": "application/json"})
            d = json.loads(urllib.request.urlopen(req, timeout=20).read())
            r = d["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            out = []
            for i, t in enumerate(r.get("timestamp") or []):
                o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
                if None in (o, h, l, c):
                    continue
                out.append((datetime.fromtimestamp(t, IST), o, h, l, c))
            last_price = r.get("meta", {}).get("regularMarketPrice")
            return out, last_price
        except Exception as e:  # noqa
            last = e
            time.sleep(4)
    raise SystemExit("Yahoo did not answer for %s: %s" % (sym, last))


def hhmm_today(s):
    s = s.strip().upper().replace(" IST", "")
    for fmt in ("%H:%M", "%I:%M %p"):
        try:
            t = datetime.strptime(s, fmt)
            return now().replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)
        except ValueError:
            pass
    raise ValueError("bad time %r" % s)


def day_stats(rs, day):
    traded = [r for r in rs if r["date_ist"].startswith(day) and r["my_fill"]]
    realised = sum(f(r["net_pnl_inr"]) for r in traded if r["status"] == "closed")
    open_ = [r for r in traded if r["status"] == "open"]
    return traded, realised, open_


def finish(r, price, when, reason):
    sh = int(f(r["shares"]))
    pnl = (price - f(r["my_fill"])) * sh
    ch = f(r["charges_inr"])
    r.update(exit_price="%.2f" % price, exit_time=when.strftime("%H:%M"), exit_reason=reason,
             pnl_inr="%.2f" % pnl, net_pnl_inr="%.2f" % (pnl - ch),
             pnl_pct_of_capital="%.3f" % ((pnl - ch) / CAPITAL * 100), status="closed")


def cmd_status(_):
    rs = rows()
    traded, realised, open_ = day_stats(rs, today())
    cfg = jload(os.path.join(TD, "config.json"))
    open_pnl = 0.0
    for r in open_:
        _, lp = bars(r["ticker"])
        open_pnl += (f(lp) - f(r["my_fill"])) * int(f(r["shares"]))
        print("OPEN %s %s @ %s  last %s  stop %s target %s" % (r["shares"], r["ticker"], r["my_fill"], lp,
                                                               r["stop"], r["target"]))
    seen = sorted({r["ticker"] for r in rs if r["date_ist"].startswith(today())})
    print("Today: %d trades, realised net ₹%.0f, open ₹%.0f, seen: %s" % (len(traded), realised, open_pnl,
                                                                        ",".join(seen) or "-"))
    stop = len(traded) >= int(cfg["max_trades_per_day"]) or (realised + open_pnl) <= -float(cfg["max_daily_loss_inr"])
    print("ENTRIES: %s" % ("STOP" if stop else "OK"))


def cmd_open(a):
    sym = a[0].upper()
    note = a[2] if len(a) > 2 and a[1] == "--note" else ""
    plan = jload(os.path.join(TD, "plan.json"))
    od = jload(os.path.join(TD, "orders.json"))["orders"][0]
    pr = jload(os.path.join(TD, "prices.json"))["prices"]
    if plan["symbol"] != sym or od["tradingsymbol"] != sym or sym not in pr:
        raise SystemExit("plan/orders/prices are not all for %s: re-run the pipeline" % sym)
    if plan.get("date") != today():
        raise SystemExit("plan is not today's")
    fill = float(pr[sym])
    if fill <= float(plan["stop"]):
        raise SystemExit("last price %.2f <= stop %s: breakout failed, skip it" % (fill, plan["stop"]))
    rs = rows()
    if any(r["ticker"] == sym and r["date_ist"].startswith(today()) for r in rs):
        raise SystemExit("%s already logged today" % sym)
    tm, tmc = {}, {}
    try:
        t = jload(os.path.join(TD, "timemachine.json"))
        if t["plan"]["symbol"] == sym:
            tm, tmc = t["mc"], t["history"]
    except Exception:  # noqa
        pass
    qty = int(od["quantity"])
    ch = f(tm.get("charges_round_trip")) * qty / max(int(f(tm.get("qty"), 1)), 1) if tm else 0.0
    verdict = ""
    if tm:
        verdict = "take" if f(tm["avg_R"]) >= 0 and f(tmc.get("avg_R")) >= 0 else "skip"
    rs.append(dict(date_ist=now().strftime("%Y-%m-%d %H:%M"), ticker=sym, setup="orb 15m", side="buy",
                   signal_entry=plan["entry"], signal_time=plan.get("entry_time", ""), my_fill="%.2f" % fill,
                   fill_time=now().strftime("%H:%M"), stop=plan["stop"], target=plan["target"],
                   flat_by=plan.get("flat_by", "15:00"), shares=qty, charges_inr="%.2f" % ch,
                   tm_target_first_pct=round(f(tm.get("p_target")) * 100, 1) if tm else "",
                   tm_stop_first_pct=round(f(tm.get("p_stop")) * 100, 1) if tm else "",
                   tm_avg_R=tm.get("avg_R", ""), tm_avg_R_net=tm.get("avg_R_net", ""),
                   hist_signals=tmc.get("triggered", ""), hist_avg_R=tmc.get("avg_R", ""),
                   tm_verdict=verdict, status="open", notes=("auto paper; " + note).strip("; ")))
    save(rs)
    risk = (fill - float(plan["stop"])) * qty
    print("OPENED %d %s @ %.2f  stop %s  target %s  flat by %s  risk ₹%.0f  TM %s" % (
        qty, sym, fill, plan["stop"], plan["target"], plan.get("flat_by"), risk, verdict))


def cmd_skip(a):
    sym, reason = a[0].upper(), " ".join(a[1:])
    rs = rows()
    sig = ""
    try:
        p = jload(os.path.join(TD, "plan.json"))
        if p["symbol"] == sym:
            sig = p["entry"]
    except Exception:  # noqa
        pass
    rs.append(dict(date_ist=now().strftime("%Y-%m-%d %H:%M"), ticker=sym, setup="orb 15m", side="buy",
                   signal_entry=sig, shares=0, exit_reason="not placed", status="skipped", notes=reason))
    save(rs)
    print("SKIPPED %s: %s" % (sym, reason))


def cmd_check(_):
    rs = rows()
    n = now()
    any_open = False
    for r in rs:
        if r["status"] != "open":
            continue
        any_open = True
        bs, lp = bars(r["ticker"])
        fill_t = hhmm_today(r["fill_time"])
        stop, tgt = f(r["stop"]), f(r["target"])
        flat = hhmm_today(r["flat_by"] or "15:00")
        done = False
        for (t, o, h, l, c) in bs:
            if t < fill_t:
                continue
            if t >= flat:
                break
            hit_s, hit_t = l <= stop, h >= tgt
            if hit_s:
                finish(r, min(o, stop), t, "stop")
                done = True
                break
            if hit_t:
                finish(r, max(o, tgt), t, "target")
                done = True
                break
        if not done and n >= flat:
            px = f(lp) or (bs[-1][4] if bs else f(r["my_fill"]))
            finish(r, px, n, "flat-by %s" % r["flat_by"])
            done = True
        if done:
            print("CLOSED %s %s @ %s (%s) net ₹%s = %s%%" % (r["shares"], r["ticker"], r["exit_price"],
                                                           r["exit_reason"], r["net_pnl_inr"],
                                                           r["pnl_pct_of_capital"]))
        else:
            print("HOLD %s %s @ %s last %s (stop %s, target %s) open ₹%.0f" % (
                r["shares"], r["ticker"], r["my_fill"], lp, r["stop"], r["target"],
                (f(lp) - f(r["my_fill"])) * int(f(r["shares"]))))
    save(rs)
    if not any_open:
        print("No open positions.")


def cmd_closeall(_):
    rs = rows()
    for r in rs:
        if r["status"] == "open":
            _, lp = bars(r["ticker"])
            finish(r, f(lp), now(), "close-out")
            print("CLOSED %s %s @ %s (close-out) net ₹%s" % (r["shares"], r["ticker"], r["exit_price"],
                                                             r["net_pnl_inr"]))
    save(rs)


def cmd_summary(a):
    day = a[1] if len(a) > 1 and a[0] == "--date" else today()
    rs = rows()
    traded, realised, open_ = day_stats(rs, day)
    closed = [r for r in traded if r["status"] == "closed"]
    wins = sum(1 for r in closed if f(r["net_pnl_inr"]) > 0)
    print("%s: %d trades (%d open), %d wins; net ₹%.2f = %.2f%% of ₹1,00,000" % (
        day, len(traded), len(open_), wins, realised, realised / CAPITAL * 100))
    print("ticker  fill  exit  reason  net_inr  tm_verdict")
    for r in traded:
        print(r["ticker"], r["my_fill"], r["exit_price"], r["exit_reason"], r["net_pnl_inr"], r["tm_verdict"])
    for v in ("take", "skip"):
        s = [f(r["net_pnl_inr"]) for r in closed if r["tm_verdict"] == v]
        print("TM %s: %d trades, net ₹%.2f" % (v, len(s), sum(s)))
    sk = [r for r in rs if r["date_ist"].startswith(day) and r["status"] == "skipped"]
    print("Skipped/blocked signals: %d" % len(sk))


if __name__ == "__main__":
    cmds = {"status": cmd_status, "open": cmd_open, "skip": cmd_skip, "check": cmd_check,
            "closeall": cmd_closeall, "summary": cmd_summary}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(2)
    cmds[sys.argv[1]](sys.argv[2:])
