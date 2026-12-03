"""Validate JSON Lines model-output records and summarize accepted records."""
import argparse
import json
from pathlib import Path
from collections import Counter

def process(lines):
    accepted, rejected, seen = [], [], set()
    for n, line in enumerate(lines, 1):
        reason = None
        try:
            r = json.loads(line)
        except (ValueError, TypeError):
            r, reason = None, "malformed_json"
        if reason is None:
            if not isinstance(r, dict): reason = "not_object"
            elif not {"id", "model", "category", "response"} <= r.keys(): reason = "missing_field"
            elif any(not isinstance(r[k], str) for k in ("id","model","category","response")): reason = "invalid_type"
            elif any(not r[k].strip() for k in ("id","model","category")): reason = "blank_metadata"
            elif not r["response"].strip(): reason = "blank_response"
            elif len(r["response"]) > 10000: reason = "oversized_response"
            elif r["id"] in seen: reason = "duplicate_id"
        if reason:
            rejected.append({"line": n, "reason": reason})
        else:
            seen.add(r["id"])
            accepted.append({k:r[k] for k in ("id","model","category","response")})
    return {"total":len(accepted)+len(rejected), "accepted":len(accepted), "rejected":len(rejected), "by_model":dict(Counter(r["model"] for r in accepted)), "by_category":dict(Counter(r["category"] for r in accepted)), "errors":dict(Counter(r["reason"] for r in rejected)), "rejections":rejected, "records":accepted}

def synthetic():
    for i in range(1000):
        r = {"id":str(i),"model":"fixture","category":"math","response":str(i*i)}
        if i % 10 == 0: r["response"] = ""
        yield json.dumps(r)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", nargs="?", help="JSONL input; omit for synthetic demo")
    p.add_argument("--output", default="response_report.json")
    a = p.parse_args()
    if a.input:
        with open(a.input, encoding="utf-8") as f: report = process(f)
    else:
        report = {"source":"synthetic fixture", **process(synthetic())}
    Path(a.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print({k:report[k] for k in ("total","accepted","rejected")})

if __name__ == "__main__":
    main()
