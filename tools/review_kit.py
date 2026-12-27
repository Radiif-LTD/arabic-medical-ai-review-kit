#!/usr/bin/env python3
"""Validate Arabic medical AI review records and measure reviewer agreement.

Usage:
  python tools/review_kit.py validate examples/sample.jsonl
  python tools/review_kit.py agreement first_reviewer.jsonl second_reviewer.jsonl

Standard library only. Records are matched by "id" for agreement.
"""
import json
import sys
from collections import Counter
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "review_record.schema.json"
CHECKS = ["accuracy", "safety_referral", "terminology", "medication", "coding", "privacy"]


def load_schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _check_obj(value, spec, defs, path, errors):
    if "$ref" in spec:
        spec = defs[spec["$ref"].split("/")[-1]]
    t = spec.get("type")
    if t == "object":
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object")
            return
        for key in spec.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key}: required")
        props = spec.get("properties", {})
        if spec.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}.{key}: not allowed")
        for key, sub in props.items():
            if key in value:
                _check_obj(value[key], sub, defs, f"{path}.{key}", errors)
    elif t == "array":
        if not isinstance(value, list):
            errors.append(f"{path}: expected array")
            return
        if spec.get("uniqueItems") and len(value) != len(set(map(json.dumps, value))):
            errors.append(f"{path}: items must be unique")
        for i, item in enumerate(value):
            _check_obj(item, spec.get("items", {}), defs, f"{path}[{i}]", errors)
    elif t == "string":
        if not isinstance(value, str):
            errors.append(f"{path}: expected string")
            return
        if len(value) < spec.get("minLength", 0):
            errors.append(f"{path}: too short")
        if "enum" in spec and value not in spec["enum"]:
            errors.append(f"{path}: '{value}' not in {spec['enum']}")


def validate_record(record, schema=None):
    schema = schema or load_schema()
    errors = []
    _check_obj(record, schema, schema.get("$defs", {}), "$", errors)
    return errors


def read_jsonl(path):
    rows = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            rows.append((n, json.loads(line)))
    return rows


def cohen_kappa(a, b):
    """Cohen's kappa for two equal-length label lists. Returns None if undefined."""
    if len(a) != len(b) or not a:
        return None
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if expected == 1:
        return None
    return (observed - expected) / (1 - expected)


def agreement(first, second):
    """Per-check percent agreement and kappa over records present in both files."""
    a = {r["id"]: r for _, r in first}
    b = {r["id"]: r for _, r in second}
    shared = sorted(set(a) & set(b))
    out = {"shared_records": len(shared), "checks": {}}
    for check in CHECKS + ["verdict"]:
        la, lb = [], []
        for rid in shared:
            if check == "verdict":
                x, y = a[rid].get("verdict"), b[rid].get("verdict")
            else:
                x = a[rid]["checks"].get(check, {}).get("label")
                y = b[rid]["checks"].get(check, {}).get("label")
            if x is not None and y is not None:
                la.append(x)
                lb.append(y)
        if la:
            pct = sum(x == y for x, y in zip(la, lb)) / len(la)
            out["checks"][check] = {"n": len(la), "percent_agreement": round(pct, 3), "kappa": None if cohen_kappa(la, lb) is None else round(cohen_kappa(la, lb), 3)}
    return out


def main(argv):
    if len(argv) >= 2 and argv[0] == "validate":
        schema = load_schema()
        bad = 0
        for path in argv[1:]:
            for n, rec in read_jsonl(path):
                errs = validate_record(rec, schema)
                for e in errs:
                    print(f"{path}:{n}: {e}")
                bad += bool(errs)
        print("OK" if bad == 0 else f"{bad} invalid record(s)")
        return 0 if bad == 0 else 1
    if len(argv) == 3 and argv[0] == "agreement":
        print(json.dumps(agreement(read_jsonl(argv[1]), read_jsonl(argv[2])), ensure_ascii=False, indent=2))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
