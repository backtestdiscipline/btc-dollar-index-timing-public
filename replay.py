"""Replay frozen EUR spot account rules. Run from the study directory."""
import csv
import hashlib
import json
import math
import statistics
from bisect import bisect_right
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

DATA = Path("data")
START = date(2021, 10, 1)
END = date(2024, 2, 23)
DAY = timedelta(days=1)
VOLUME_THRESHOLDS = [0, 2500, 10000, 25000, 50000, 100000, 250000, 500000,
                     1000000, 2500000, 5000000, 10000000, 50000000, 100000000,
                     250000000, 400000000, 500000000]
TAKER_BP = [80, 60, 38, 35, 30, 25, 22, 20, 18, 15, 12, 10, 9, 8, 7, 6, 5]


def references():
    opens, closes = {}, {}
    for kind in ("daily", "hourly"):
        name = f"kraken-{kind}.csv"
        receipt = json.loads((DATA / f"inputs-{kind}.json").read_text())[kind]
        path = DATA / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt["sha256"]
        with path.open() as f:
            for timestamp, op, _, _, close, *_ in csv.reader(f):
                time = datetime.fromtimestamp(int(timestamp), tz=timezone.utc)
                if kind == "daily":
                    opens[time.date()] = float(op)
                    closes[time.date()] = float(close)
                elif time.hour == 0:
                    opens[time.date()] = float(op)
    expected = {START + i * DAY for i in range((END - START).days + 1)}
    assert expected == opens.keys() == closes.keys()
    return opens, closes


def simulate(strategy, initial, delay, cost, opens, closes, signals, dollars, weights):
    cash, btc = initial, 0.0
    nav, trades = [], []
    fees = 0.0
    usd_dates = sorted(dollars)
    last_target = None
    for d in sorted(opens):
        origin = d - DAY * delay
        def trade(target, ref, hour):
            nonlocal cash, btc, fees
            stamp = datetime.combine(d, datetime.min.time()) + timedelta(hours=hour)
            volume = sum(r['usd_notional'] for r in trades
                         if stamp - timedelta(days=30) < r['time'] <= stamp)
            rate = TAKER_BP[bisect_right(VOLUME_THRESHOLDS, volume)-1] / 10000
            if cost != 'tiered':
                rate = 0.008 if cost == 'fixed' else 0
            desired = target * (cash + btc * ref) / ref - btc
            slip = 0 if cost == 'gross' else 0.0005
            px = ref * (1 + math.copysign(slip, desired))
            qty = min(desired, cash / (px * (1 + rate))) if desired >= 0 else desired
            units = math.floor(abs(qty) * 1e8 + 1e-8)
            qty = math.copysign(units / 1e8, qty)
            if abs(qty) < .00006 or abs(qty) * px < .45:
                return
            fee = abs(qty) * px * rate
            cash -= qty * px + fee
            btc += qty
            fees += fee
            assert cash > -1e-6 and btc > -1e-10
            usd_date = usd_dates[bisect_right(usd_dates, origin)-1]
            # Use last eligible USD quote and its contemporaneous EUR close where available.
            eur = closes.get(usd_date, ref)
            trades.append(dict(time=stamp, qty=qty, price=px, fee=fee,
                               usd_notional=abs(qty)*px*dollars[usd_date]/eur))

        target = None
        if strategy in ('var','ar') and origin in signals:
            new_target = float(float(signals[origin][strategy]) > 0)
            if new_target != last_target:
                target = last_target = new_target
        elif strategy == 'hold' and d == START:
            target = 1
        elif strategy == 'matched' and d.day == 1:
            target = weights[d]
        if target is not None:
            trade(target, opens[d], 0)
        if d == END:
            trade(0, closes[d], 24)
            if cost != 'gross':
                cash -= 1
        nav.append(cash + btc * closes[d])
    curve = [initial] + nav
    peak = initial
    drawdown = 0.0
    for value in nav:
        peak = max(peak, value)
        drawdown = max(drawdown, 1-value/peak)
    summary = dict(strategy=strategy, initial=initial, delay=delay, cost=cost,
                   end=curve[-1], cagr=(curve[-1]/initial)**(365.2425/len(nav))-1,
                   drawdown=drawdown, orders=len(trades), fees=fees)
    return nav, trades, summary


def main():
    opens, closes = references()
    dollars = {date.fromisoformat(r['date']):float(r['close']) for r in
               json.loads((DATA/'BTC-USD.CC.json').read_text())}
    with (DATA/'signals.csv').open() as f:
        signals = {date.fromisoformat(r['date']):r for r in csv.DictReader(f)}
    dates = sorted(opens)
    results = []
    for initial in (5000,10000):
        for delay in (2,3):
            run = lambda strategy, cost, weights: simulate(
                strategy, initial, delay, cost, opens, closes, signals, dollars, weights)
            gross, _, _ = run('var','gross',{})
            weights = {}
            for i, d in enumerate(dates):
                if d.day != 1:
                    continue
                weights[d] = .5
                if i >= 61:
                    hist = range(i-60,i)
                    signal_vol = statistics.stdev(gross[j]/gross[j-1]-1 for j in hist)
                    btc_vol = statistics.stdev(closes[dates[j]]/closes[dates[j-1]]-1 for j in hist)
                    weights[d] = min(1,signal_vol/btc_vol)
            for strategy in ('var','ar','matched','hold'):
                for cost in ('fixed','tiered','gross'):
                    nav, trades, summary = run(strategy,cost,weights)
                    tag = f'{strategy}-{initial}-{delay}-{cost}'
                    (DATA/f'{tag}.json').write_text(json.dumps(
                        dict(nav=list(zip(map(str,dates),nav)),trades=trades),default=str))
                    results.append(summary)
    Path('RESULTS.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__ == '__main__':
    main()
