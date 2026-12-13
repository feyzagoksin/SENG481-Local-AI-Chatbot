"""Member 5's functions: calculate_metrics() and export_conversation()."""
import json

import pytest

import adapter as A
from conftest import need_func

OLLAMA_STYLE = {"eval_count": 100, "eval_duration": 2_000_000_000,
                "total_duration": 3_000_000_000, "prompt_eval_count": 20}


@pytest.fixture
def metrics():
    return need_func(A.PERF_MODULE, A.PERF_FUNC)


def _flatten(x):
    return json.dumps(x, default=str)


def test_metrics_normal_case(metrics):
    text = _flatten(metrics(OLLAMA_STYLE))
    # 100 tokens / 2 seconds = 50 tokens/s expected
    assert "50" in text, f"expected 50 tokens/s, got: {text}"


def test_metrics_missing_fields_do_not_crash(metrics):
    assert metrics({}) is not None


def test_metrics_zero_duration_no_division_error(metrics):
    assert metrics({"eval_count": 10, "eval_duration": 0}) is not None


@pytest.fixture
def export():
    return need_func(A.EXPORT_MODULE, A.EXPORT_FUNC)


CONV = {"id": 1, "title": "Test", "messages": [
    {"role": "user", "content": "Merhaba çğış"},
    {"role": "assistant", "content": "Selam!"}]}


def test_export_json_is_valid_and_has_messages(export):
    out = export(CONV, "json")
    raw = out if isinstance(out, str) else getattr(out, "decode", lambda *_: str(out))("utf-8")
    data = json.loads(raw)
    assert "Merhaba çğış" in json.dumps(data, ensure_ascii=False)


def test_export_txt_contains_both_messages(export):
    out = export(CONV, "txt")
    raw = out if isinstance(out, str) else out.decode("utf-8")
    assert "Merhaba çğış" in raw and "Selam!" in raw


def test_export_invalid_format_is_rejected(export):
    with pytest.raises(Exception):
        export(CONV, "not-a-real-format")
