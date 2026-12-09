# Bitcoin and the US dollar index — reconstruction evidence

This is a fresh, curated public snapshot of selected source bytes from study commit `545228d26f9924e84f0ac5a3d73e6289688360c2`, released with the operator’s approval on 9 December 2026. No private working history is included, and no new empirical evaluation was performed to assemble it.

**[Read the article](https://backtestdiscipline.com/research/btc-dollar-index-timing/)**. Website deployment is separate from the source release; the page may not be live until deployment.

## What the study found

On the joint-calendar, outcome-date USD comparison, the passive gross log-return sum was +15.8362%, matching the paper's +15.8% to its reported precision. The timed gross score was −22.4953% with a VAR constant and +13.1733% without one, against +81% reported by the paper. A weekday-calendar diagnostic matched its sample counts without matching the timed result. These are retrospective diagnostics, not independent confirmation or ordinary compounded percentage gains.

A separate delayed Kraken BTC/EUR account adaptation lost 6.73% annually before costs. Rolling-volume fees and modeled friction produced CAGRs of −45.17% / −41.37% with daily-close drawdowns of 85.41% / 83.73% for independently simulated EUR 5,000 / EUR 10,000 accounts. Returns exclude personal tax and cash earns no interest. The account simulation and paper-style scores have different currencies, execution clocks and return conventions.

## Files and provenance

`SOURCE-MANIFEST.json` lists the SHA-256 of every byte-identical source copy. Code, aggregate reports and input metadata are included. Original private assignments and protocols are not included; their absence limits public inspection of the original freeze. The article explains the specification and chronology without reproducing personal research objectives.

The original acquisition helper, API payloads, price series, dated signals, fills and daily NAVs are withheld. No author PDF, figure image or copied appendix is included. The dated Figure 2 checkpoint table is also withheld because it includes a normalized vendor benchmark path; the retained report describes only the aggregate comparison and selected approximate published-chart observations.

## Inspect or rerun

Python 3.11+ and NumPy are required. No inputs are downloaded by this package. A complete rerun requires separately licensed files matching the hashes and bounded dates in `MARKET-INPUTS.json`; the package alone cannot independently reproduce market results.

In a separate working copy, provide the four inputs under `data/`: `DXY.INDX.json`, `BTC-USD.CC.json`, `kraken-daily.csv` and `kraken-hourly.csv`. Create `data/inputs-vendor.json` using the two symbol-keyed EODHD metadata entries, and `data/inputs-daily.json` / `data/inputs-hourly.json` using the corresponding single entry under its `daily` / `hourly` key. Verify hashes before use. Then run:

```sh
python3 forecast.py
python3 replay.py
python3 check_replay.py
```

The code writes fresh aggregate outputs and private dated ledgers. Keep the preserved `RESULTS.json` elsewhere before running; compare the new result to it after reconciliation. Diagnostic scripts (`attribution.py`, `intercept_check.py`, `a2_check.py`, `weekday_check.py`) use those same bounded inputs and, where needed, the generated signals. Read their source before execution. `figure2_check.py` additionally requires a separately obtained matching paper PDF, `pdfimages`, ImageMagick's `convert`, and the input-file hash hard-coded in the script. Its PDF is not distributed.

These instructions document the source implementation; snapshot assembly did not rerun it, acquire data, or validate live fills. Internal checks are not external review. Hashes establish byte identity, not independent chronology or scientific validity.

## Publication scope and licensing

The operator approved publication of code and non-reconstructible research summaries on 9 December 2026. This is not a data service. No provider prices, normalized benchmark path, dated forecast series, trade ledger or NAV series is redistributed. The recorded Kraken support guidance covers noncommercial non-reconstructible summaries; the original request concerned ETH/EUR trades rather than this exact BTC/EUR candle use. EODHD’s public terms restrict data redistribution and do not expressly resolve publication of these research statistics. No separate provider clearance is claimed. See [the rights review](PUBLICATION_RIGHTS_REVIEW.md) for the scope, recorded guidance and remaining uncertainty.

Code is released under Apache 2.0. Original prose and non-reconstructible derived results are released under CC BY-NC-SA 4.0, only to the extent of the author’s rights. Neither licence grants rights to upstream provider data. See NOTICE.
