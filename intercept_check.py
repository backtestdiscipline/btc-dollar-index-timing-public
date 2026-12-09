"""One-at-a-time reconstruction of the paper's printed bivariate equation."""
import json
from datetime import date
from pathlib import Path

import numpy as np

from forecast import MAX_LAG, verified_closes


def prediction(y, intercept):
    def fit(order, start):
        columns = [y[start-lag:len(y)-lag] for lag in range(1, order+1)]
        if intercept:
            columns.insert(0, np.ones((len(y)-start, 1)))
        x = np.column_stack(columns)
        target = y[start:]
        beta, _, rank, _ = np.linalg.lstsq(x, target, rcond=None)
        assert rank == x.shape[1]
        errors = target - x @ beta
        sign, logdet = np.linalg.slogdet(errors.T @ errors / len(target))
        assert sign > 0
        return logdet + 2 * beta.size / len(target), beta

    p = min(range(1, MAX_LAG+1), key=lambda k: fit(k, MAX_LAG)[0])
    predictors = y[-p:][::-1].ravel()
    if intercept:
        predictors = np.r_[1, predictors]
    return (predictors @ fit(p, p)[1])[0]


def run():
    manifest = json.loads(Path('MARKET-INPUTS.json').read_text())
    btc, dxy = [verified_closes(Path.cwd(), manifest, name)
                for name in ('BTC-USD.CC', 'DXY.INDX')]
    dates = sorted(d for d in btc.keys() & dxy.keys()
                   if d.weekday()<5 and btc[d]>0 and dxy[d]>0)
    y = np.diff(np.log([[btc[d], dxy[d]] for d in dates]), axis=0)
    for intercept in (True, False):
        changes, longs = [], []
        for i, d in enumerate(dates[1:]):
            if date(2021,10,1) <= d <= date(2024,2,22):
                longs.append(prediction(y[:i], intercept)>0)
                changes.append(y[i,0])
        moves = np.array(changes)
        score = moves[longs].sum()
        correct = np.sum(np.equal(longs, moves>0))
        assert len(longs)==620 and np.isclose(moves.sum(),.15836178014874913)
        if intercept:
            assert sum(longs)==436 and correct==299 and np.isclose(score,-.22495317498913717)
        print(f'intercept={intercept} long={sum(longs)} correct={correct} '
              f'n={len(longs)} log_pct={100*score:.6f} passive_pct={100*moves.sum():.6f}')


if __name__ == '__main__':
    run()
