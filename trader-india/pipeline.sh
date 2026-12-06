#!/bin/bash
# One India candidate through the pack, PAPER ONLY. Run from trader-india/.
# Usage: bash pipeline.sh SYMBOL
# Prints only key lines. Last line is RESULT: PASS / BLOCK <reason> / NOORDER <reason>.
SYM="$1"; S=../india-day-trader-skill
[ -z "$SYM" ] && { echo "usage: pipeline.sh SYMBOL"; exit 2; }
echo '{"orders": []}' > trader-in/orders.json
python3 $S/india-entry/entry.py check "$SYM" --write > /tmp/in_entry.txt 2>&1
grep -iE "triggered|last close|waiting|expired" /tmp/in_entry.txt | head -3
python3 $S/india-exit/exit.py plan --write > /tmp/in_exit.txt 2>&1
grep -E "^\s*(Entry|Stop|Target|Reward:risk)" /tmp/in_exit.txt
if ! grep -q "Wrote trader-in/plan.json" /tmp/in_exit.txt; then
  echo "RESULT: NOORDER exit plan refused: $(grep -iE 'refuse|no plan|cannot' /tmp/in_exit.txt | head -1)"; exit 0; fi
python3 $S/india-alerts/alerts.py quote "$SYM" --write 2>&1 | grep -E "^$SYM|^[A-Z&-]+ +NSE" | head -1
FB=$(python3 -c "
import json; p=json.load(open('trader-in/plan.json')); pr=json.load(open('trader-in/prices.json'))['prices']
orr=p.get('opening_range') or {}; hi=orr.get('high') if isinstance(orr,dict) else None
last=pr.get('$SYM')
print('failed breakout: last %s below range high %s' % (last, hi) if (hi and last and last < hi) else '')" 2>/dev/null)
[ -n "$FB" ] && { echo "RESULT: NOORDER $FB"; exit 0; }
python3 $S/india-timemachine/timemachine.py run --write --risk-inr 1000 > /tmp/in_tm.txt 2>&1
grep -E "target first|stop first|Average R|^History" /tmp/in_tm.txt
python3 $S/india-budget/size.py --write > /tmp/in_size.txt 2>&1
grep -E "^Sized at|binds|^No order" /tmp/in_size.txt
if grep -q "^No order" /tmp/in_size.txt; then
  echo "RESULT: NOORDER $(grep '^No order' /tmp/in_size.txt | cut -c1-160)"; exit 0; fi
python3 -c "import json,sys; o=json.load(open('trader-in/orders.json'))['orders']; sys.exit(0 if o and o[0]['tradingsymbol']=='$SYM' else 1)" \
  || { echo "RESULT: NOORDER $(tail -1 /tmp/in_size.txt | cut -c1-160)"; exit 0; }
python3 $S/india-risk/check.py > /tmp/in_risk.txt 2>&1
if grep -q "BLOCK" /tmp/in_risk.txt; then
  echo "RESULT: BLOCK $(grep -A2 BLOCK /tmp/in_risk.txt | tr '\n' ' ' | cut -c1-200)"
elif grep -q "PASS" /tmp/in_risk.txt; then
  echo "RESULT: PASS"
else
  echo "RESULT: NOORDER risk check gave no verdict: $(tail -2 /tmp/in_risk.txt | tr '\n' ' ')"
fi
