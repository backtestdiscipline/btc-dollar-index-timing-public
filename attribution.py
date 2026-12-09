"""Reconcile the frozen signs to Section 2.3 of Arain and Snudden."""
import csv
import hashlib
import io
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

data = Path('data')
manifest = json.loads(Path('MARKET-INPUTS.json').read_text())


def verified(name, digest):
    raw = (data / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    return raw.decode()


usd_record = manifest['BTC-USD.CC']
usd = {date.fromisoformat(r['date']): (r['open'], r['close']) for r in
       json.loads(verified(usd_record['file'], usd_record['sha256']))}
eur_record = manifest['daily']
eur = {datetime.fromtimestamp(int(r[0]), timezone.utc).date(): (float(r[1]), float(r[4]))
       for r in csv.reader(io.StringIO(verified(eur_record['file'], eur_record['sha256'])))}
signals = {date.fromisoformat(r['date']): float(r['var']) > 0 for r in csv.DictReader(
    io.StringIO(verified('signals.csv','8972d6af2db06e6b4c0b5a52045d31b82a72ae3f4c51bfcf487cfe52ef651469')))}
dates = sorted(signals)
assert dates[0] == date(2021,10,1) and dates[-2:] == [date(2024,2,22),date(2024,2,23)]
for name, market in [('EODHD USD',usd),('Kraken EUR',eur)]:
    changes = [math.log(market[end][1]/market[start][1]) for start,end in zip(dates, dates[1:])]
    logs = math.fsum(move for start,move in zip(dates,changes) if signals[start])
    delayed = [(d+timedelta(days=2), signals[d]) for d in dates if d+timedelta(days=2)<=dates[-1]]
    delayed_log = 0
    for i,(start,held) in enumerate(delayed):
        if held:
            exit_price = market[delayed[i+1][0]][0] if i+1<len(delayed) else market[dates[-1]][1]
            delayed_log += math.log(exit_price/market[start][0])
    print(name, dict(intervals=len(changes), long=sum(signals[d] for d in dates[:-1]),
                     correct=sum(signals[d]==(r>0) for d,r in zip(dates,changes)),
                     passive_log=math.fsum(changes),long_log=logs,
                     long_compound=math.expm1(logs),delayed_compound=math.expm1(delayed_log)))
    if name == 'Kraken EUR':
        gross = next(r for r in json.loads(Path('RESULTS.json').read_text())
                     if (r['strategy'],r['cost'],r['initial'],r['delay'])==('var','gross',5000,2))
        assert abs(gross['end']/5000-math.exp(delayed_log)) < 1e-6

# Post-hoc endpoint check motivated solely by the passive benchmark.
from forecast import forecasts, verified_closes
root = Path.cwd()
vendor = json.loads((data/'inputs-vendor.json').read_text())
btc = verified_closes(root, vendor, 'BTC-USD.CC')
dxy = verified_closes(root, vendor, 'DXY.INDX')
first = date(2021,9,30)
prior = sorted(d for d in btc.keys() & dxy.keys() if d.weekday()<5 and d<=first and btc[d]>0 and dxy[d]>0)
day, var, _, _ = next(forecasts(prior,btc,dxy,first_origin=first))
assert day == first
calendar = [first]+dates[:-1]
aligned = {**signals,first:var>0}
moves = [math.log(usd[b][1]/usd[a][1]) for a,b in zip(calendar,calendar[1:])]
print('Outcome-date USD',dict(intervals=len(moves),long=sum(aligned[d] for d in calendar[:-1]),
    passive_log=math.fsum(moves),correct=sum(aligned[d]==(r>0) for d,r in zip(calendar,moves)),
    long_log=math.fsum(r for d,r in zip(calendar,moves) if aligned[d])))
