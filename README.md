# compact-json-for-llm: reduce JSON tokens in LLM prompts without teaching the model a new format

```
pip install compact-json-for-llm            # extras: [tiktoken] for exact counts, [toon] for the TOON candidate
cjl compare data.json                       # tokens and bytes: pretty, compact, columnar, CSV, TOON
cjl pack data.json --drop-null --float-digits 4 --max-str 200      # smallest valid text on stdout, receipt on stderr
cjl expand packed.json                      # back to the original structure
```

```python
from compact_json_for_llm import pack, expand, Trim

out = pack(data, trims=Trim(drop_null=True, drop_keys=["*.avatar_url"], keep=["id"]), legend=True)
out.text, out.report  # format, tokens, tokens_by_candidate, tokenizer, estimated, trims, lossy_types
```

- **Picks the cheapest format per payload, measured.** Compact JSON, columnar JSON, CSV (flat tables only, `allow_csv` or policy `any`) and TOON (extra installed) are rendered and counted; the smallest wins, the legend line included.
- **Still valid JSON.** Uniform object arrays become `{"$cols":[...],"$rows":[[...],...]}`; any JSON parser reads it and `expand()` restores the structure. Colliding `$cols` / `$rows` keys are escaped and un-escaped.
- **Trims with a receipt.** `drop_null`, `drop_empty`, `drop_keys` globs, `float_digits`, `max_str` (`…[+812 chars]`), `max_items` (`"…+87 more"`); `keep` protects keys; the report counts what each rule removed. Policy `lossless` forbids trims.
- **Deterministic**: same input, options and tokenizer give the same bytes (`ensure_ascii=False`, compact separators, input key order).
- Without `tiktoken` the count is `bytes / 4` and is labelled `estimated`. No LLM calls, no new format, no TOON encoder of its own.

Exit codes: 0 ok, 2 usage, 3 input is not valid JSON, 4 `--max-tokens` still exceeded after trims.

`benchmarks/run.py` compares formats on three generated payload shapes (not downloaded API responses).

## Limits

- Per-item key order inside a columnar array follows the first item (key sets must match).
- CSV turns types into text and the report flags it.
- Not benchmarked against real model tokenizers in this build unless `tiktoken` is installed.

MIT licensed.
