"""Opt-in trims, each counted. Nothing is removed unless you asked for that rule, and `keep` protects the keys you name."""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Trim:
    drop_null: bool = False
    drop_empty: bool = False
    drop_keys: list[str] = field(default_factory=list)
    float_digits: int | None = None
    max_str: int | None = None
    max_items: int | None = None
    keep: list[str] = field(default_factory=list)

    @property
    def active(self) -> bool:
        return bool(
            self.drop_null
            or self.drop_empty
            or self.drop_keys
            or self.float_digits is not None
            or self.max_str is not None
            or self.max_items is not None
        )


def _match(pattern: str, key: str, path: str) -> bool:
    """A pattern without a dot names a key at any depth; one with a dot is matched against the dotted key path (`*.avatar_url`)."""
    return fnmatch.fnmatchcase(path, pattern) if "." in pattern else fnmatch.fnmatchcase(key, pattern)


def apply(value: Any, t: Trim) -> tuple[Any, dict[str, int]]:
    counts: dict[str, int] = {}

    def bump(rule: str, n: int = 1) -> None:
        counts[rule] = counts.get(rule, 0) + n

    def kept(key: str, path: str) -> bool:
        return any(_match(p, key, path) for p in t.keep)

    def walk(v: Any, path: str, protected: bool) -> Any:
        if isinstance(v, dict):
            out: dict[str, Any] = {}
            for k, x in v.items():
                p = f"{path}.{k}" if path else k
                prot = protected or kept(k, p)
                if not prot and t.drop_keys and any(_match(g, k, p) for g in t.drop_keys):
                    bump("drop_keys")
                    continue
                if not prot and t.drop_null and x is None:
                    bump("drop_null")
                    continue
                y = walk(x, p, prot)
                if not prot and t.drop_empty and (y == "" or y == [] or y == {}):
                    bump("drop_empty")
                    continue
                out[k] = y
            return out
        if isinstance(v, list):
            items = [walk(x, path, protected) for x in v]
            if not protected and t.max_items is not None and len(items) > t.max_items:
                bump("max_items", len(items) - t.max_items)
                return [*items[: t.max_items], f"…+{len(items) - t.max_items} more"]
            return items
        if protected:
            return v
        if isinstance(v, bool) or v is None:
            return v
        if isinstance(v, float) and t.float_digits is not None:
            r = float(f"{v:.{t.float_digits}g}")
            if r != v:
                bump("float_digits")
            return r
        if isinstance(v, str) and t.max_str is not None and len(v) > t.max_str:
            bump("max_str", len(v) - t.max_str)
            return f"{v[: t.max_str]}…[+{len(v) - t.max_str} chars]"
        return v

    return walk(value, "", False), counts
