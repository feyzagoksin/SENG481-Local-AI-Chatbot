"""
backend/llm.py tests that need NO Ollama: the Ollama client is replaced with a fake one.
"""
from types import SimpleNamespace

import pytest

import adapter as A
from conftest import need_module


@pytest.fixture
def llm(monkeypatch):
    mod = need_module(A.LLM_MODULE)
    monkeypatch.setattr(mod, "list_models", lambda: list(A.EXPECTED_MODELS))
    return mod


def fake_client(content, calls=None):
    class FakeClient:
        def chat(self, **kwargs):
            if calls is not None:
                calls.append(kwargs)
            return SimpleNamespace(message=SimpleNamespace(content=content),
                                   eval_count=10, eval_duration=1_000_000_000)
    return FakeClient()


MSG = [{"role": "user", "content": "Merhaba"}]


def test_successful_generation_returns_documented_fields(llm, monkeypatch):
    monkeypatch.setattr(llm, "client", fake_client("Merhaba!"))
    out = llm.generate_response(messages=MSG, model="qwen2.5:1.5b")
    assert out["response"] == "Merhaba!"
    assert out["model"] == "qwen2.5:1.5b"
    assert out["eval_count"] == 10 and out["eval_duration"] == 1_000_000_000
    assert out["response_time"] >= 0


def test_unsupported_model_raises_model_not_found(llm):
    with pytest.raises(llm.ModelNotFoundError):
        llm.generate_response(messages=MSG, model="gpt-4")


def test_empty_messages_raise_value_error(llm):
    with pytest.raises(ValueError):
        llm.generate_response(messages=[], model="qwen2.5:1.5b")


@pytest.mark.parametrize("temperature", [-0.1, 2.1])
def test_invalid_temperature_raises_value_error(llm, temperature):
    with pytest.raises(ValueError):
        llm.generate_response(messages=MSG, model="qwen2.5:1.5b", temperature=temperature)


def test_invalid_max_tokens_raises_value_error(llm):
    with pytest.raises(ValueError):
        llm.generate_response(messages=MSG, model="qwen2.5:1.5b", max_tokens=0)


def test_thinking_mode_on_a_non_thinking_model_is_rejected(llm):
    with pytest.raises(ValueError):
        llm.generate_response(messages=MSG, model="qwen2.5:3b", think=True)


def test_thinking_models_receive_the_think_flag_and_others_do_not(llm, monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "client", fake_client("ok", calls))
    llm.generate_response(messages=MSG, model="qwen3:4b", think=True)
    llm.generate_response(messages=MSG, model="qwen2.5:3b")
    assert calls[0].get("think") is True
    assert "think" not in calls[1]


def test_sampling_options_are_forwarded(llm, monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "client", fake_client("ok", calls))
    llm.generate_response(messages=MSG, model="qwen2.5:1.5b", temperature=0.2, max_tokens=64)
    assert calls[0]["options"]["temperature"] == 0.2
    assert calls[0]["options"]["num_predict"] == 64


def test_empty_model_answer_raises_empty_response_error(llm, monkeypatch):
    """E.g. qwen3 spent the whole token budget thinking and never wrote the final answer."""
    monkeypatch.setattr(llm, "client", fake_client("   "))
    with pytest.raises(llm.EmptyResponseError):
        llm.generate_response(messages=MSG, model="qwen3:4b", think=True)


@pytest.mark.xfail(strict=False, reason=(
    "KNOWN BUG: with think=False, qwen3:4b returns its reasoning followed by </think> and the answer; "
    "generate_response passes it through unchanged. Reported to member 1 (backend/llm.py)."))
def test_qwen3_reasoning_before_closing_think_tag_is_removed(llm, monkeypatch):
    raw = "Okay, the user asks for the capital of Turkey. Let me think...\n</think>\n\nThe capital of Turkey is Ankara."
    monkeypatch.setattr(llm, "client", fake_client(raw))
    out = llm.generate_response(messages=MSG, model="qwen3:4b", think=False)
    assert out["response"] == "The capital of Turkey is Ankara."
