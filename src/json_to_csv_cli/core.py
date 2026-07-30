"""Core conversion logic for json-to-csv-cli.

Flattening rule (JSON -> CSV)
------------------------------
Each JSON object in the input array is flattened into a single CSV row:

* Nested objects are flattened with dot-joined keys, e.g. ``{"address":
  {"city": "NYC"}}`` becomes the column ``address.city``.
* Lists (at any depth) are *not* expanded into columns. Instead the list
  value is JSON-encoded (``json.dumps``) and stored as a single string in
  the cell for that key, e.g. ``{"tags": ["a", "b"]}`` becomes the column
  ``tags`` with the cell value ``["a", "b"]``.
* Scalar values (str, int, float, bool, null) are written as-is.
* The column set is the union of every flattened key across all objects,
  in first-seen order. Objects missing a given key get an empty cell.

Un-flattening rule (CSV -> JSON, --reverse)
--------------------------------------------
CSV has no type system, so every cell is read back as a plain string,
with one exception: a cell whose contents parse as valid JSON *and*
decode to a list is converted back into a JSON array (this reverses the
list-encoding fallback above). Dot-joined column names are split back
into nested objects.
"""
from __future__ import annotations

import csv
import io
import json
from typing import Any


def flatten(obj: Any, prefix: str = "") -> dict[str, Any]:
    """Flatten a single JSON-compatible value into a dot-keyed dict.

    Dicts recurse with a dot-joined prefix. Lists are JSON-encoded as a
    single string value. Everything else is stored as-is.
    """
    flat: dict[str, Any] = {}
    if isinstance(obj, dict):
        if not obj and prefix:
            flat[prefix] = {}
        for key, value in obj.items():
            new_key = f"{prefix}.{key}" if prefix else str(key)
            flat.update(flatten(value, new_key))
    elif isinstance(obj, list):
        flat[prefix] = json.dumps(obj)
    else:
        flat[prefix] = obj
    return flat


def collect_columns(rows: list[dict[str, Any]]) -> list[str]:
    """Return the union of flattened keys across all rows, first-seen order."""
    columns: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row:
            if key not in seen:
                seen.add(key)
                columns.append(key)
    return columns


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def json_to_csv(data: list[dict[str, Any]]) -> str:
    """Convert a list of (possibly nested) JSON objects into a CSV string."""
    flat_rows = [flatten(obj) for obj in data]
    columns = collect_columns(flat_rows)

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in flat_rows:
        writer.writerow({col: _cell(row.get(col, "")) for col in columns})
    return buf.getvalue()


def _maybe_parse_list(value: str) -> Any:
    stripped = value.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            return value
        if isinstance(parsed, list):
            return parsed
    return value


def unflatten(flat: dict[str, str]) -> dict[str, Any]:
    """Reconstruct a nested dict from a dot-keyed flat dict of strings."""
    result: dict[str, Any] = {}
    for compound_key, value in flat.items():
        parts = compound_key.split(".")
        cursor = result
        for part in parts[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[parts[-1]] = _maybe_parse_list(value)
    return result


def csv_to_json(csv_text: str) -> list[dict[str, Any]]:
    """Convert a CSV string back into a list of JSON objects."""
    reader = csv.DictReader(io.StringIO(csv_text))
    return [unflatten(dict(row)) for row in reader]
