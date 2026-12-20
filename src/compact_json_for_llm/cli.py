"""cjl pack | compare | expand: text on stdout, the report on stderr."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from . import __version__, choose
from .trim import Trim

EXIT_OK, EXIT_USAGE, EXIT_BAD_JSON, EXIT_OVER = 0, 2, 3, 4


def read(path: str) -> str:
    return sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()  # noqa: SIM115


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cjl", description="Reduce JSON tokens in LLM prompts without a new format.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("pack")
    k.add_argument("file", nargs="?", default="-")
    k.add_argument("--policy", choices=choose.POLICIES, default="json_only")
    k.add_argument("--legend", action="store_true")
    k.add_argument("--allow-csv", action="store_true")
    k.add_argument("--drop-null", action="store_true")
    k.add_argument("--drop-empty", action="store_true")
    k.add_argument("--drop-keys", action="append", default=[], metavar="GLOB")
    k.add_argument("--keep", action="append", default=[], metavar="GLOB")
    k.add_argument("--float-digits", type=int)
    k.add_argument("--max-str", type=int)
    k.add_argument("--max-items", type=int)
    k.add_argument("--tokenizer", default="o200k_base")
    k.add_argument("--max-tokens", type=int)
    k.add_argument("--report", choices=["text", "json"], default="text")
    c = sub.add_parser("compare")
    c.add_argument("file", nargs="?", default="-")
    c.add_argument("--tokenizer", default="o200k_base")
    e = sub.add_parser("expand")
    e.add_argument("file", nargs="?", default="-")
    a = p.parse_args(argv)
    try:
        raw = read(a.file)
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_USAGE
    try:
        if a.cmd == "expand":
            print(json.dumps(choose.expand(raw), ensure_ascii=False, indent=2))
            return EXIT_OK
        data = json.loads(raw)
    except json.JSONDecodeError as error:
        print(f"error: the input is not valid JSON ({error})", file=sys.stderr)
        return EXIT_BAD_JSON
    if a.cmd == "compare":
        rows = choose.compare(data, a.tokenizer)
        w = max(len(r[0]) for r in rows)
        print(f"{'format':<{w}}  tokens  bytes")
        for name, tok, byt in rows:
            print(f"{name:<{w}}  {tok:>6}  {byt:>5}")
        return EXIT_OK
    t = Trim(a.drop_null, a.drop_empty, a.drop_keys, a.float_digits, a.max_str, a.max_items, a.keep)
    try:
        res = choose.pack(
            data,
            policy=a.policy,
            trims=t,
            legend=a.legend,
            allow_csv=a.allow_csv,
            tokenizer=a.tokenizer,
            max_tokens=a.max_tokens,
        )
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_USAGE
    sys.stdout.write(res.text + "\n")
    r = res.report
    if a.report == "json":
        print(json.dumps(asdict(r)), file=sys.stderr)
    else:
        by = ", ".join(f"{n} {v}" for n, v in r.tokens_by_candidate.items())
        print(
            f"format: {r.format} | {r.tokens} tokens{' (estimated)' if r.estimated else ''} [{r.tokenizer}] | candidates: {by}"
            + (f" | trims: {r.trims}" if r.trims else "")
            + (" | CSV is lossy for types" if r.lossy_types else ""),
            file=sys.stderr,
        )
    if r.over_budget:
        print(f"error: still over --max-tokens {a.max_tokens} after trims", file=sys.stderr)
        return EXIT_OVER
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
