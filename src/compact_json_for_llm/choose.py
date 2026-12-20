"""Render every candidate, count tokens (legend included), and keep the smallest."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from . import columnar as col
from . import formats, trim
from .tokens import make_counter
from .trim import Trim

POLICIES = ("json_only", "any", "lossless")


@dataclass
class Report:
    format: str
    tokens: int
    tokens_by_candidate: dict[str, int]
    tokenizer: str
    estimated: bool
    trims: dict[str, int] = field(default_factory=dict)
    lossy_types: bool = False
    over_budget: bool = False


@dataclass
class Packed:
    text: str
    report: Report


def pack(
    data: Any,
    *,
    policy: str = "json_only",
    trims: Trim | None = None,
    legend: bool = False,
    allow_csv: bool = False,
    tokenizer: str = "o200k_base",
    count_fn: Callable[[str], int] | None = None,
    max_tokens: int | None = None,
) -> Packed:
    if policy not in POLICIES:
        raise ValueError(f"policy must be one of {', '.join(POLICIES)}")
    t = trims or Trim()
    if policy == "lossless" and t.active:
        raise ValueError("the lossless policy forbids trims; remove them or choose another policy")
    counter = make_counter(tokenizer, count_fn)
    value, counts = trim.apply(data, t) if t.active else (data, {})
    cands: dict[str, str] = {"compact": formats.compact(value)}
    cc = formats.columnar(value)
    if cc != cands["compact"]:
        cands["columnar"] = (formats.LEGEND + "\n" + cc) if legend else cc
    lossy = False
    if policy == "any" or allow_csv:
        if (c := formats.csv_text(value)) is not None:
            cands["csv"] = c
    if policy == "any" and (tx := formats.toon_text(value)) is not None:
        cands["toon"] = tx
    sizes = {k: counter.count(v) for k, v in cands.items()}
    best = min(sizes, key=lambda k: (sizes[k], 0 if k == "compact" else 1))
    if best == "csv":
        lossy = formats.csv_is_lossy(value)
    rep = Report(
        best,
        sizes[best],
        sizes,
        counter.name,
        counter.estimated,
        counts,
        lossy,
        max_tokens is not None and sizes[best] > max_tokens,
    )
    return Packed(cands[best], rep)


def compare(
    data: Any, tokenizer: str = "o200k_base", count_fn: Callable[[str], int] | None = None
) -> list[tuple[str, int, int]]:
    """(format, tokens, bytes) for pretty JSON, compact JSON, columnar JSON, CSV and TOON, so you see which baseline you are beating."""
    counter = make_counter(tokenizer, count_fn)
    rows = [
        ("pretty json", formats.pretty(data)),
        ("compact json", formats.compact(data)),
        ("columnar json", formats.columnar(data)),
        ("csv", formats.csv_text(data)),
        ("toon", formats.toon_text(data)),
    ]
    return [(n, counter.count(t), len(t.encode("utf-8"))) for n, t in rows if t is not None]


def expand(text: str) -> Any:
    """Parse packed JSON (a leading legend line is ignored) and restore every columnar array."""
    if text.lstrip().startswith(formats.LEGEND[:20]):
        text = text.split("\n", 1)[1] if "\n" in text else ""
    return col.expand(json.loads(text))
