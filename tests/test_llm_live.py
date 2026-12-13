"""
Tests that need a REAL Ollama. Normally skipped; run them (with Ollama running) using:
    python -m pytest tests/test_llm_live.py --live -v
"""
import pytest

import adapter as A
from conftest import need_func, need_module

pytestmark = pytest.mark.live
MSG = [{"role": "user", "content": "Sadece 'tamam' yaz."}]


def test_list_models_contains_supported_models():
    models = need_func(A.LLM_MODULE, A.LLM_LIST_MODELS)()
    for m in A.EXPECTED_MODELS:
        assert m in str(models), f"{m} is not listed (did you run: ollama pull {m} ?)"


def test_generate_response_returns_text_and_model():
    gen = need_func(A.LLM_MODULE, A.LLM_GENERATE)
    out = gen(messages=MSG, model="qwen2.5:1.5b")
    assert out["response"].strip()
    assert out["model"] == "qwen2.5:1.5b"


def test_generate_response_returns_metrics():
    gen = need_func(A.LLM_MODULE, A.LLM_GENERATE)
    out = gen(messages=MSG, model="qwen2.5:1.5b")
    for key in ("response_time", "eval_count", "eval_duration"):
        assert key in out, f"{key} is missing from the result"
    assert out["eval_count"] > 0


def test_unknown_model_raises_model_not_found():
    gen = need_func(A.LLM_MODULE, A.LLM_GENERATE)
    err = getattr(need_module(A.LLM_MODULE), "ModelNotFoundError", Exception)
    with pytest.raises(err):
        gen(messages=MSG, model="olmayan-model:1b")
