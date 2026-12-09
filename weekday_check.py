"""Audit the effect of including BTC moves on weekdays missing a DXY print."""
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from intercept_check import prediction, verified_closes

START = date(2017, 2, 23)
END = date(2024, 2, 23)
FIRST_OUTCOME = date(2021, 10, 1)
LAST_OUTCOME = date(2024, 2, 22)


def score(dates, btc, index, constant):
    y = np.diff(np.log([[btc[d], index[d]] for d in dates]), axis=0)
    return {d: (dates[i], bool(prediction(y[:i], constant) > 0), float(y[i, 0]))
            for i, d in enumerate(dates[1:]) if FIRST_OUTCOME <= d <= LAST_OUTCOME}


def main():
    manifest = json.loads(Path('MARKET-INPUTS.json').read_text())
    btc, dxy = [verified_closes(Path.cwd(), manifest, name)
                for name in ('BTC-USD.CC', 'DXY.INDX')]
    days = [START + timedelta(days=i) for i in range((END - START).days + 1)]
    days = [d for d in days if d.weekday() < 5]
    carried = {}
    last = None
    for d in days:
        if d in dxy:
            last = dxy[d]
        assert btc[d] > 0 and last is not None and last > 0
        carried[d] = last
    joint = [d for d in days if d in dxy]
    missing = [d for d in days if d not in dxy]
    print('Missing DXY weekdays:', ', '.join(map(str, missing)))
    for constant, control in [(True, -22.495317), (False, 13.173269)]:
        old = score(joint, btc, dxy, constant)
        new = score(days, btc, carried, constant)
        assert len(old) == 620 and len(new) == 625
        scores = []
        for label, rows in [('joint', old), ('weekday', new)]:
            held = sum(r for _, long, r in rows.values() if long) * 100
            hits = sum(long == (r > 0) for _, long, r in rows.values())
            passive = sum(r for _, _, r in rows.values()) * 100
            assert np.isclose(passive, 15.836178)
            scores.append(held)
            print(label, constant, 'n', len(rows), 'long', sum(x[1] for x in rows.values()),
                  'correct', hits, 'accuracy', hits/len(rows), 'gross', held, 'passive', passive)
        assert np.isclose(scores[0], control)
        split_new = set()
        split_old = set()
        for d,(prev, _, _) in old.items():
            if prev != new[d][0]:
                split_old.add(d)
                split_new.update(day for day in new if prev < day <= d)
        assert len(split_old) == 5 and len(split_new) == 10
        local = 100 * (sum(new[d][1]*new[d][2] for d in split_new)
                       - sum(old[d][1]*old[d][2] for d in split_old))
        other = 100 * sum((int(new[d][1])-int(old[d][1]))*old[d][2]
                          for d in old.keys()-split_old)
        assert np.isclose(local+other, scores[1]-scores[0])
        print('change in split intervals', local, 'change elsewhere', other)


if __name__ == '__main__':
    main()
