#!/usr/bin/env python3
"""Generate private expanding VAR and AR BTC return forecasts."""

import csv
import hashlib
import json
import math
from datetime import date
from pathlib import Path


START = date(2017, 2, 23)
FIRST_ORIGIN = date(2021, 10, 1)
END = date(2024, 2, 23)
MAX_LAG = 5
ROOT = Path(__file__).resolve().parent


def verified_closes(root, manifest, symbol):
    filename = f"{symbol}.json"
    entry = manifest[symbol]
    if entry["file"] != filename:
        raise ValueError(f"unexpected file in manifest for {symbol}")
    source = (root / "data" / filename).read_bytes()
    if hashlib.sha256(source).hexdigest() != entry["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {filename}")
    rows = json.loads(source)
    if not isinstance(rows, list) or not rows or len(rows) != entry["rows"]:
        raise ValueError(f"unexpected EODHD row count for {filename}")
    closes = {}
    for row in rows:
        day = date.fromisoformat(row["date"])
        if not START <= day <= END:
            raise ValueError(f"out-of-window date {day} in {filename}")
        if day in closes:
            raise ValueError(f"duplicate date {day} in {filename}")
        close = row["close"]
        if close is not None and not math.isfinite(close):
            raise ValueError(f"nonfinite close at {day} in {filename}")
        closes[day] = close
    return closes


class ExpandingOLS:
    """Keep the QR factor of the augmented [predictors, responses] matrix."""

    def __init__(self, parameters, responses):
        self.parameters = parameters
        self.responses = responses
        self.width = parameters + responses
        self.triangular = [[0.0] * self.width for _ in range(self.width)]
        self.count = 0

    def add(self, predictors, response):
        row = predictors + response
        self.count += 1
        for index, existing in enumerate(self.triangular):
            if row[index] == 0.0:
                continue
            diagonal = math.hypot(existing[index], row[index])
            cosine = existing[index] / diagonal
            sine = row[index] / diagonal
            existing[index] = diagonal
            for col in range(index + 1, self.width):
                prior, current = existing[col], row[col]
                existing[col] = cosine * prior + sine * current
                row[col] = cosine * current - sine * prior

    def aic(self):
        # The response block factors the residual crossproduct. Divide by the
        # common sample size for Gaussian maximum likelihood covariance.
        residual_logdet = 2 * sum(
            math.log(self.triangular[index][index])
            for index in range(self.parameters, self.width)
        ) - self.responses * math.log(self.count)
        # Covariance parameters are constant within each model family.
        return residual_logdet + 2 * self.parameters * self.responses / self.count

    def predict_btc(self, predictors):
        coefficients = [0.0] * self.parameters
        for index in reversed(range(self.parameters)):
            row = self.triangular[index]
            subtotal = math.fsum(
                row[col] * coefficients[col] for col in range(index + 1, self.parameters)
            )
            coefficients[index] = (row[self.parameters] - subtotal) / row[index]
        return math.fsum(value * coefficient for value, coefficient in zip(predictors, coefficients))


def lagged(returns, endpoint, order):
    return [1.0] + [
        value for offset in range(order) for value in returns[endpoint - offset]
    ]


def forecasts(days, btc, dxy, first_origin=FIRST_ORIGIN):
    joint_returns = [
        [math.log(btc[day] / btc[prior]), math.log(dxy[day] / dxy[prior])]
        for prior, day in zip(days, days[1:])
    ]
    btc_returns = [row[:1] for row in joint_returns]
    families = []
    for returns in (joint_returns, btc_returns):
        responses = len(returns[0])
        order_fits = []
        for order in range(1, MAX_LAG + 1):
            parameters = 1 + order * responses
            order_fits.append((order, ExpandingOLS(parameters, responses), ExpandingOLS(parameters, responses)))
        families.append((returns, order_fits))

    for index, day in enumerate(days[1:]):
        row_forecasts = []
        for returns, order_fits in families:
            for order, full, common in order_fits:
                if index >= order:
                    predictors = lagged(returns, index - 1, order)
                    full.add(predictors, returns[index])
                    if index >= MAX_LAG:
                        common.add(predictors, returns[index])
            if day >= first_origin:
                if order_fits[-1][2].count <= order_fits[-1][2].width:
                    raise ValueError(f"insufficient common-sample training rows at {day}")
                order, full, _ = min(order_fits, key=lambda fit: fit[2].aic())
                row_forecasts.append(full.predict_btc(lagged(returns, index, order)))
        if row_forecasts:
            yield day, *row_forecasts, btc[day]


def main(root=ROOT):
    manifest = json.loads((root / "data/inputs-vendor.json").read_text())
    dxy = verified_closes(root, manifest, "DXY.INDX")
    btc = verified_closes(root, manifest, "BTC-USD.CC")
    days = sorted(
        day for day in dxy.keys() & btc.keys()
        if day.weekday() < 5 and (btc[day] or 0) > 0 and (dxy[day] or 0) > 0
    )
    if len(days) < 2 or days[0] != START or days[-1] < FIRST_ORIGIN:
        raise ValueError("no usable training and signal period on the joint calendar")
    rows = list(forecasts(days, btc, dxy))
    with (root / "data/signals.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("date", "var", "ar", "usd"))
        writer.writerows(rows)
    print(f"Wrote {len(rows)} forecasts, {rows[0][0]} through {rows[-1][0]}")


if __name__ == "__main__":
    main()
