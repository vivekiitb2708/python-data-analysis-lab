# Python Data Analysis Lab

Maintainer: Vivek Kumar Verma.

An AI-assisted learning project for cleaning CSV measurements, reporting
sample statistics, and fitting a straight-line calibration model.
This implementation, example dataset, tests, and documentation were newly
written for this project; they do not reuse the reference repository's files.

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

Nine unit tests are supplied. They have not yet been executed in the preparation session.
Run the command above before reporting a passing test count.

## Learning exercise

Change one valid absorbance measurement, rerun the analysis, and explain
why the slope and R-squared change. Add a test for a CSV with only invalid rows.

## Authorship

Prepared with AI assistance for Vivek Kumar Verma's portfolio learning.
Review, run, and extend the implementation before describing your personal contributions.
