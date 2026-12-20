"""Uniform arrays of objects become {"$cols": [...], "$rows": [[...], ...]}: keys stop repeating per row, and expand() puts them back."""

from __future__ import annotations

import re
from typing import Any

COLS, ROWS = "$cols", "$rows"
ESCAPABLE = re.compile(r"^\$+(cols|rows)$")


def _escape_key(k: str) -> str:
    return "$" + k if ESCAPABLE.match(k) else k


def _unescape_key(k: str) -> str:
    return k[1:] if re.match(r"^\$\$+(cols|rows)$", k) else k


def is_uniform(items: list[Any]) -> bool:
    """At least two objects with the same set of keys (and at least one key)."""
    if len(items) < 2 or not all(isinstance(i, dict) for i in items):
        return False
    keys = set(items[0])
    return bool(keys) and all(set(i) == keys for i in items)


def to_columnar(value: Any) -> Any:
    """The whole document with every uniform object array replaced by its columnar form, recursively. Key order comes from the first item."""
    if isinstance(value, dict):
        return {_escape_key(k): to_columnar(v) for k, v in value.items()}
    if isinstance(value, list):
        if is_uniform(value):
            cols = list(value[0])
            return {COLS: list(cols), ROWS: [[to_columnar(item[c]) for c in cols] for item in value]}
        return [to_columnar(v) for v in value]
    return value


def _is_marker(d: dict[str, Any]) -> bool:
    return (
        set(d) == {COLS, ROWS}
        and isinstance(d[COLS], list)
        and isinstance(d[ROWS], list)
        and all(isinstance(r, list) and len(r) == len(d[COLS]) for r in d[ROWS])
    )


def expand(value: Any) -> Any:
    """The inverse of to_columnar(), including escaped marker keys."""
    if isinstance(value, dict):
        if _is_marker(value):
            cols = value[COLS]
            return [{c: expand(v) for c, v in zip(cols, row, strict=True)} for row in value[ROWS]]
        return {_unescape_key(k): expand(v) for k, v in value.items()}
    if isinstance(value, list):
        return [expand(v) for v in value]
    return value
