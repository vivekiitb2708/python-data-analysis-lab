"""Profile JSONL model records with disk-backed uniqueness and no response retention."""
import argparse
import json
import sqlite3
import tempfile
from collections import Counter
from pathlib import Path

REQUIRED = ("id", "model", "category", "response")


def parse_record(line, max_response):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate key")
            obj[key] = value
        return obj

    def reject_constant(value):
        raise ValueError("nonfinite constant")

    try:
        row = json.loads(line, object_pairs_hook=unique, parse_constant=reject_constant)
        json.dumps(row, allow_nan=False)
    except (ValueError, TypeError, RecursionError):
        return None, "malformed_json"
    if not isinstance(row, dict):
        return None, "not_object"
    if any(key not in row for key in REQUIRED):
        return None, "missing_field"
    if any(not isinstance(row[key], str) for key in REQUIRED):
        return None, "invalid_type"
    if any(not row[key].strip() for key in REQUIRED):
        return None, "blank_field"
    if len(row["response"]) > max_response:
        return None, "oversized_response"
    return row, None


def profile(lines, max_response=10000, max_line=50000):
    if type(max_response) is not int or type(max_line) is not int or not 0 < max_response <= max_line:
        raise ValueError("Invalid size limits")
    errors = Counter()
    accepted = total = length_sum = 0
    shortest = longest = None
    with tempfile.TemporaryDirectory() as tmp:
        db = sqlite3.connect(Path(tmp) / "seen.db")
        try:
            db.execute("CREATE TABLE seen(id TEXT PRIMARY KEY NOT NULL)")
            for line in lines:
                total += 1
                if len(line) > max_line:
                    errors["oversized_line"] += 1
                    continue
                row, error = parse_record(line, max_response)
                if error:
                    errors[error] += 1
                    continue
                if db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (row["id"],)).rowcount == 0:
                    errors["duplicate_id"] += 1
                    continue
                accepted += 1
                size = len(row["response"])
                length_sum += size
                shortest = size if shortest is None else min(shortest, size)
                longest = size if longest is None else max(longest, size)
            db.commit()
        finally:
            db.close()
    return {"total": total, "accepted": accepted, "rejected": total-accepted,
            "errors": dict(sorted(errors.items())), "response_characters": {
                "minimum": shortest, "maximum": longest, "mean": length_sum/accepted if accepted else None}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    with args.input.open(encoding="utf-8") as handle:
        report = profile(handle)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
