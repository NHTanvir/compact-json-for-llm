"""The candidate renderings. JSON and RFC 4180 CSV never change; TOON is only used when its own package is installed."""

from __future__ import annotations

import csv
import io
import json
from typing import Any

from .columnar import to_columnar


def pretty(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def compact(value: Any) -> str:
    """No whitespace, input key order, non-ASCII kept: the same input always gives the same bytes."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def columnar(value: Any) -> str:
    return compact(to_columnar(value))


PRIMITIVE = (str, int, float, bool, type(None))


def is_flat_table(value: Any) -> bool:
    if not isinstance(value, list) or len(value) < 1 or not all(isinstance(r, dict) and r for r in value):
        return False
    keys = list(value[0])
    return all(list(r) == keys and all(isinstance(v, PRIMITIVE) for v in r.values()) for r in value)


def csv_text(value: Any) -> str | None:
    """CSV for a flat table of primitives, or None. Fields with commas, quotes or newlines are quoted per RFC 4180."""
    if not is_flat_table(value):
        return None
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    keys = list(value[0])
    w.writerow(keys)
    for row in value:
        w.writerow(
            [
                "" if v is None else ("true" if v is True else "false" if v is False else v)
                for v in (row[k] for k in keys)
            ]
        )
    return out.getvalue().rstrip("\n")


def csv_is_lossy(value: Any) -> bool:
    """CSV turns everything into text: numbers, booleans and null cannot be told apart from strings."""
    return is_flat_table(value) and any(not isinstance(v, str) for r in value for v in r.values())


def toon_text(value: Any) -> str | None:
    try:
        import toon_format
    except ImportError:
        return None
    try:
        return str(toon_format.encode(value))
    except Exception:
        return None


LEGEND = "$cols names the fields; each $rows entry is one record."
