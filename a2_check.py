"""Score frozen forecast signs by realized return size."""
import csv
import json
from datetime import date
from pathlib import Path

import numpy as np

from intercept_check import prediction, verified_closes

manifest = json.loads(Path('MARKET-INPUTS.json').read_text())
btc, dxy = [verified_closes(Path.cwd(), manifest, name)
            for name in ('BTC-USD.CC', 'DXY.INDX')]
dates = sorted(d for d in btc.keys() & dxy.keys()
               if d.weekday() < 5 and btc[d] > 0 and dxy[d] > 0)
returns = np.diff(np.log([[btc[d], dxy[d]] for d in dates]), axis=0)
indices = [i for i,d in enumerate(dates[1:]) if date(2021,10,1) <= d <= date(2024,2,22)]
moves = returns[indices,0]
rows = []
for constant, previous_hits, previous_score in [(True,299,-22.495317),(False,303,13.173269)]:
    long = np.array([prediction(returns[:i], constant)>0 for i in indices])
    hit = long == (moves>0)
    held = moves * long * 100
    assert len(hit)==620 and hit.sum()==previous_hits and abs(held.sum()-previous_score)<1e-6
    for sample, reference in [('full',returns[:,0]),('evaluation',moves)]:
        mean, sigma = reference.mean(), reference.std(ddof=1)
        for k in (1,2,3):
            extreme = abs(moves-mean) > k*sigma
            for label, mask in [('nonextreme',~extreme),('extreme',extreme)]:
                rows.append(dict(constant=constant, sample=sample, k=k, bucket=label,
                    reference_n=len(reference), mean_pct=mean*100, sd_pct=sigma*100,
                    n=int(mask.sum()), hits=int(hit[mask].sum()), held_log_pct=held[mask].sum()))
            near, far = rows[-2:]
            assert near['hits']+far['hits']==previous_hits and near['n']+far['n']==620
            assert np.isclose(near['held_log_pct']+far['held_log_pct'],previous_score)
with Path('A2-RESULTS.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
