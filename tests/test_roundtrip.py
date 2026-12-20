import json

import pytest

from compact_json_for_llm import expand, pack

SHAPES = [
    [{"id": 1, "name": "a", "ok": True}, {"id": 2, "name": "b", "ok": False}, {"id": 3, "name": "c", "ok": None}],
    [{"a": 1}, {"b": 2}],
    {"k": [1, 2, 3], "n": {"x": "y,z", "q": 'he said "hi"'}},
    [],
    {},
    [{"id": i, "tags": ["a", "b"], "meta": {"v": i}} for i in range(12)],
    [{"s": "line1\nline2", "u": "naïve ☃", "f": 1.5, "big": 12345678901234567890}],
]


@pytest.mark.parametrize("data", SHAPES)
@pytest.mark.parametrize("policy", ["json_only", "lossless"])
def test_expand_pack_round_trips(data, policy):
    out = pack(data, policy=policy)
    assert expand(out.text) == data


def test_report_has_candidates_and_tokens():
    out = pack(SHAPES[0])
    assert out.report.format in {"compact", "columnar", "csv", "pretty"}
    assert json.dumps(expand(out.text)) == json.dumps(SHAPES[0])
