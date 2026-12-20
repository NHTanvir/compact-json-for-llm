"""Token counting: tiktoken when it is installed, otherwise a labelled estimate (bytes / 4), or your own function."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Counter:
    count: Callable[[str], int]
    name: str
    estimated: bool


def make_counter(tokenizer: str = "o200k_base", count_fn: Callable[[str], int] | None = None) -> Counter:
    if count_fn is not None:
        return Counter(count_fn, "custom", False)
    try:
        import tiktoken

        enc = tiktoken.get_encoding(tokenizer)
        return Counter(lambda s: len(enc.encode(s, disallowed_special=())), tokenizer, False)
    except Exception:
        return Counter(lambda s: math.ceil(len(s.encode("utf-8")) / 4), "bytes/4 estimate", True)
