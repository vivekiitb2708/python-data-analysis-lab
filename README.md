# Python Data Analysis Lab

[![Live Demo](https://img.shields.io/badge/Live_Demo-Launch_DataLens-5965B0?style=for-the-badge)](https://vivekiitb2708.github.io/python-data-analysis-lab/web/)

[![Python Tests](https://github.com/vivekiitb2708/python-data-analysis-lab/actions/workflows/portfolio-tests.yml/badge.svg)](https://github.com/vivekiitb2708/python-data-analysis-lab/actions/workflows/portfolio-tests.yml)

A Python toolkit for cleaning CSV measurements, calculating descriptive
statistics, and fitting a straight-line calibration model. It reports rejected
rows and exports analysis results as JSON, using only the Python standard library.

## Run

Python 3.10 or later. No third-party dependencies.

```sh
python analysis.py
python -m unittest -v
python analysis.py data/measurements.csv --output report.json
```

Run commands from the repository root. The output file is overwritten on rerun.

## Data and results

The included data is synthetic, not a real laboratory experiment.
Columns must be concentration,absorbance, in that order.
Six valid pairs follow absorbance = 0.1 * concentration + 0.02.
Three intentionally malformed rows demonstrate rejection reporting.

Expected example results (analytically calculated, not a recorded execution):
6 valid rows; 3 rejected rows; mean absorbance 0.27;
sample variance 0.035; slope 0.1; intercept 0.02; R-squared approximately 1.
The perfect fit was deliberately constructed and is not evidence of predictive quality.

## Behavior and limitations

- Rejects missing, nonnumeric, non-finite, and extra-column rows; reports CSV record numbers.
- Keeps finite outliers and duplicates; it does not silently alter measurements.
- Sample variance is undefined (null) for one observation.
- Regression requires two distinct concentration values.
- R-squared is undefined (null) when absorbance is constant.
- No valid rows produces an error; an unavailable regression still permits summary output.
- Assumes a linear relationship. No causal claims, uncertainty intervals, or held-out validation.
- No LLM integration or automatic scientific interpretation.
- Extreme floating-point magnitudes may overflow; use appropriately scaled measurements.

## Validation status

Nine original unit tests are supplied, with ten additional response-pipeline tests. A successful GitHub Actions run has been verified; see the linked workflow for current results.

## Learning exercise

Change one valid absorbance measurement, rerun the analysis, and explain
why the slope and R-squared change. Add a test for a CSV with only invalid rows.

## December 2026 extension

AI-assisted `response_pipeline.py` adds JSONL validation of supplied model-output records, eight rejection categories, duplicate detection, and per-model/category summaries. Run `python response_pipeline.py` for a 1,000-record synthetic fixture or `python response_pipeline.py input.jsonl` for supplied records. Expected fixture counts: 900 accepted, 100 rejected; not production metrics. Ten additional unit tests are included. Existing scientific CSV analysis is unchanged.


## Continuous integration

A successful GitHub Actions workflow run has been verified. See the status badge above for the latest run. Synthetic data and tests do not establish production performance.

## DataLens — interactive browser studio

Interactive measurement cleaning, descriptive statistics, regression scatterplot, downloadable report and JSONL validation. Browser supports simple unquoted numeric CSV, bounded rows and scaled values; full CSV parsing remains in Python. Rejection reason wording may differ.

The responsive website includes animated graphics, charts or evaluation bars, hover transitions and reduced-motion support. It is an AI-assisted educational implementation; no backend or API keys are required.

From the repository root, run `python -m http.server 8001 --bind 127.0.0.1` and open [http://127.0.0.1:8001/web/](http://127.0.0.1:8001/web/). Enable GitHub Pages from main / (root) in Settings → Pages to publish the live demo.

Run `node web/test.js` with Node.js 22 and Python installed. CI checks the original Python tests and the browser logic on Windows and Ubuntu. This is logic-level verification, not full browser interaction testing.
