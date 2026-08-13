from __future__ import annotations

import uuid
from typing import Any

SCHEMA_VERSION = "1.0.0"


def op_ingest_validation(data):
    records, required = data.get("records", []), data.get("required_fields", [])
    errors = [{"index": i, "missing": [f for f in required if row.get(f) is None]}
              for i, row in enumerate(records)]
    errors = [error for error in errors if error["missing"]]
    return {"accepted": len(records) - len(errors), "rejected": len(errors), "errors": errors}
def op_normalize_enrich(data):
    def clean(value):
        return " ".join(value.strip().split()) if isinstance(value, str) else value
    records = [{key: clean(value) for key, value in row.items()} for row in data.get("records", [])]
    return {"records": records, "normalized": len(records)}
def op_etl_data_quality(data):
    records, key = data.get("records", []), data.get("key")
    seen, duplicates = set(), []
    for index, row in enumerate(records):
        value = row.get(key) if key else None
        if key and value in seen:
            duplicates.append(index)
        seen.add(value)
    missing = sum(value is None for row in records for value in row.values())
    return {"rows": len(records), "missing_values": missing, "duplicate_rows": duplicates}


OPERATIONS = {
    "ingest-validation": op_ingest_validation,
    "normalize-enrich": op_normalize_enrich,
    "etl-data-quality": op_etl_data_quality
}


def dispatch(envelope: dict[str, Any]) -> dict[str, Any]:
    module = envelope.get("module")
    if module not in OPERATIONS:
        raise ValueError(f"unknown module: {module}")
    run_id = str(envelope.get("run_id") or uuid.uuid4())
    output = OPERATIONS[module](envelope.get("input") or {})
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "module": module,
        "output": output,
        "lineage": {"run_id": run_id, "module": module},
    }
