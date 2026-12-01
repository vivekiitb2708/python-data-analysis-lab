"""CSV measurement analysis. Python 3.10+, standard library only."""
import csv
import json
import math
import statistics
from pathlib import Path


def read_measurements(path):
    """Keep finite numeric pairs and record why each rejected row failed."""
    valid, rejected = [], []
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["concentration", "absorbance"]:
            raise ValueError("Expected concentration,absorbance columns in that order.")
        for row_number, row in enumerate(reader, start=2):
            try:
                if None in row:
                    raise ValueError("extra columns")
                pair = tuple(float(row[key]) for key in reader.fieldnames)
                if not all(math.isfinite(value) for value in pair):
                    raise ValueError("non-finite value")
                valid.append(pair)
            except (TypeError, ValueError) as error:
                rejected.append({"row": row_number, "reason": str(error)})
    return valid, rejected


def summarize(values):
    values = list(values)
    if not values or not all(math.isfinite(v) for v in values):
        raise ValueError("Provide at least one finite number.")
    return {
        "count": len(values),
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "sample_variance": statistics.variance(values) if len(values) > 1 else None,
        "minimum": min(values),
        "maximum": max(values),
    }


def fit_line(pairs):
    """Ordinary least squares: absorbance = slope * concentration + intercept."""
    if len(pairs) < 2:
        raise ValueError("Regression needs at least two valid pairs.")
    xs, ys = zip(*pairs)
    if not all(math.isfinite(v) for v in (*xs, *ys)):
        raise ValueError("Regression inputs must be finite.")
    x_mean, y_mean = statistics.mean(xs), statistics.mean(ys)
    spread = sum((x - x_mean) ** 2 for x in xs)
    if spread == 0:
        raise ValueError("Regression needs at least two distinct concentrations.")
    slope = sum((x - x_mean) * (y - y_mean) for x, y in pairs) / spread
    intercept = y_mean - slope * x_mean
    residual = sum((y - (slope * x + intercept)) ** 2 for x, y in pairs)
    total = sum((y - y_mean) ** 2 for y in ys)
    return {"slope": slope, "intercept": intercept,
            "r_squared": None if total == 0 else 1 - residual / total}


def analyze(path):
    pairs, rejected = read_measurements(path)
    if not pairs:
        raise ValueError("No valid measurements remain.")
    report = {"valid_rows": len(pairs), "rejected_rows": rejected,
              "absorbance": summarize(y for _, y in pairs)}
    try:
        report["regression"] = fit_line(pairs)
    except ValueError as error:
        report["regression"] = {"unavailable": str(error)}
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", default="data/measurements.csv")
    parser.add_argument("--output", default="report.json")
    args = parser.parse_args()
    try:
        result = analyze(args.csv_file)
        rendered = json.dumps(result, indent=2, allow_nan=False)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Analysis failed: {error}\n")
