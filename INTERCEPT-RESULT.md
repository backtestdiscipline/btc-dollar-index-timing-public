# Does the printed VAR intercept explain the forecast gap?
The paper's displayed bivariate equation has no constant. The authors may have suppressed a deterministic term in notation. The pre-run commit 095bf40 selected that single difference after the earlier result was known.

| Outcome-date USD evaluation | With constant | Without constant | Paper |
|---|---:|---:|---:|
| Gross sum of held BTC log returns | −22.4953% | +13.1733% | +81% |
| Correct directional forecasts | 299/620 | 303/620 | 52.6% |
| Positive forecasts | 436 | 328 | 305 reported trade days (325 trades in prose) |
| Passive sum of BTC log returns | +15.8362% | +15.8362% | +15.8% |

Removing the intercept moved gross performance by 35.67 percentage points and reduced long exposure by 108 intervals. The result remains 67.83 points below the paper and 2.66 points below passive BTC on the same gross scale. The positive forecast count and reported trade counts may use different definitions. The control independently reproduces the previous baseline with direct NumPy least squares. The timing rule here scores historical USD forecasts at their origin closes. It has no modeled account costs, EUR CAGR or daily drawdown. It supplies no change to the closed Kraken account decision. No holdout data were used. A dated forecast file or original authors' model code would distinguish further differences directly.
