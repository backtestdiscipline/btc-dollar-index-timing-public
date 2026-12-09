"""Reconcile each retained fill against daily account cash and BTC inventory."""
import csv
import json
from datetime import datetime, timezone
from math import isclose
from pathlib import Path

data = Path('data')
with (data/'kraken-daily.csv').open() as f:
    marks = {datetime.fromtimestamp(int(row[0]), timezone.utc).date().isoformat():
             float(row[4]) for row in csv.reader(f)}
results = json.loads(Path('RESULTS.json').read_text())
assert len(results) == 48
for result in results:
    tag = '{strategy}-{initial}-{delay}-{cost}'.format(**result)
    ledger = json.loads((data / (tag+'.json')).read_text())
    cash = result['initial']
    btc = 0
    fills = iter(ledger['trades'])
    trade = next(fills,None)
    assert len(ledger['nav']) == len(marks) == 876
    for i, (day, value) in enumerate(ledger['nav']):
        final = i == len(marks)-1
        while trade and (trade['time'][:10] <= day or final):
            btc += trade['qty']
            cash -= trade['qty'] * trade['price'] + trade['fee']
            trade = next(fills,None)
        if final and result['cost'] != 'gross':
            cash -= 1
        assert isclose(cash+btc*marks[day],value,abs_tol=1e-6)
    assert abs(btc)<1e-8 and isclose(result['end'],cash,abs_tol=.001)
    assert len(ledger['trades']) == result['orders']
    assert isclose(sum(t['fee'] for t in ledger['trades']),result['fees'])
print('48 ledgers reconciled to all 876 daily marks and ending cash.')
