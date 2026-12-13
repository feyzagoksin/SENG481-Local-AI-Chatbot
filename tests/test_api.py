"""Backend API tests. A real Ollama is NOT used; the LLM is replaced with fake (mock) functions."""
import pytest

import adapter as A
from conftest import need_module, patch_everywhere

pytest.importorskip("fastapi")
pytest.importorskip("httpx", reason="needed by TestClient: pip install httpx")


@pytest.fixture
def client(db, monkeypatch):
    from fastapi.testclient import TestClient
    mod = need_module(A.APP_MODULE)
    app = getattr(mod, A.APP_NAME)
    patch_everywhere(monkeypatch, A.LLM_GENERATE, lambda *a, **k: A.FAKE_LLM_RESULT)
    patch_everywhere(monkeypatch, A.LLM_LIST_MODELS, lambda *a, **k: list(A.EXPECTED_MODELS))
    return TestClient(app)


def create_conversation(client):
    r = client.post(A.URL_CONVERSATIONS, json={"title": "API testi"})
    assert r.status_code in (200, 201), r.text
    body = r.json()
    return body.get("id") or body.get("conversation_id")


def make_error(name, message="test error"):
    cls = getattr(need_module(A.LLM_MODULE), name, None)
    if cls is None:
        pytest.skip(f"{A.LLM_MODULE}.{name} does not exist")
    try:
        return cls(message)
    except TypeError:
        return cls()


def test_health_endpoint(client):
    assert client.get(A.URL_HEALTH).status_code == 200


def test_models_endpoint_lists_models(client):
    r = client.get(A.URL_MODELS)
    assert r.status_code == 200
    assert "qwen2.5:3b" in r.text


def test_create_and_list_conversations(client):
    assert create_conversation(client) is not None
    r = client.get(A.URL_CONVERSATIONS)
    assert r.status_code == 200
    body = r.json()
    assert len(body if isinstance(body, list) else body.get("conversations", [])) >= 1


def test_chat_saves_user_and_assistant_messages(client):
    cid = create_conversation(client)
    r = client.post(A.URL_CHAT, json=A.chat_payload(cid, "Merhaba"))
    assert r.status_code == 200, r.text
    assert "Sahte yanıt" in r.text
    detail = client.get(A.URL_CONVERSATION.format(id=cid))
    assert detail.status_code == 200
    assert "Merhaba" in detail.text and "Sahte yanıt" in detail.text


def test_second_message_sends_previous_messages_to_model(client, monkeypatch):
    """Context test: the list sent to the model on the 2nd request must include the 1st message."""
    sent = []

    def spy(*a, **k):
        sent.append(k.get("messages") if "messages" in k else a[0])
        return A.FAKE_LLM_RESULT

    patch_everywhere(monkeypatch, A.LLM_GENERATE, spy)
    cid = create_conversation(client)
    client.post(A.URL_CHAT, json=A.chat_payload(cid, "Adım Deniz"))
    client.post(A.URL_CHAT, json=A.chat_payload(cid, "Adım neydi?"))
    assert len(sent) == 2
    second = " ".join(m["content"] for m in sent[1])
    assert "Adım Deniz" in second and "Adım neydi?" in second


def test_chat_with_empty_message_is_rejected(client):
    cid = create_conversation(client)
    r = client.post(A.URL_CHAT, json=A.chat_payload(cid, ""))
    assert 400 <= r.status_code < 500


def test_chat_with_missing_fields_is_rejected(client):
    assert 400 <= client.post(A.URL_CHAT, json={}).status_code < 500


def test_chat_with_unknown_conversation_returns_404(client):
    r = client.post(A.URL_CHAT, json=A.chat_payload(987654, "Merhaba"))
    assert r.status_code == 404


def test_get_unknown_conversation_returns_404(client):
    assert client.get(A.URL_CONVERSATION.format(id=987654)).status_code == 404


def test_delete_conversation(client):
    cid = create_conversation(client)
    assert client.delete(A.URL_CONVERSATION.format(id=cid)).status_code in (200, 204)
    assert client.get(A.URL_CONVERSATION.format(id=cid)).status_code == 404


@pytest.mark.parametrize("err_name,status", A.LLM_ERROR_STATUS)
def test_llm_errors_give_right_http_code_and_save_nothing(client, monkeypatch, err_name, status):
    """If the LLM fails: correct HTTP status and no half-saved (single message) record."""
    err = make_error(err_name)

    def boom(*a, **k):
        raise err

    patch_everywhere(monkeypatch, A.LLM_GENERATE, boom)
    cid = create_conversation(client)
    r = client.post(A.URL_CHAT, json=A.chat_payload(cid, "kaydedilmemeli"))
    assert r.status_code == status, r.text
    assert "kaydedilmemeli" not in client.get(A.URL_CONVERSATION.format(id=cid)).text


def test_value_error_from_llm_gives_422(client, monkeypatch):
    def boom(*a, **k):
        raise ValueError("invalid setting")

    patch_everywhere(monkeypatch, A.LLM_GENERATE, boom)
    cid = create_conversation(client)
    assert client.post(A.URL_CHAT, json=A.chat_payload(cid, "x")).status_code == 422


def test_failed_chat_unlocks_conversation(client, monkeypatch):
    """After an error the conversation must not stay locked: the next request must not get 409."""
    state = {"fail": True}

    def flaky(*a, **k):
        if state["fail"]:
            raise make_error("OllamaConnectionError")
        return A.FAKE_LLM_RESULT

    patch_everywhere(monkeypatch, A.LLM_GENERATE, flaky)
    cid = create_conversation(client)
    assert client.post(A.URL_CHAT, json=A.chat_payload(cid, "bir")).status_code == 503
    state["fail"] = False
    assert client.post(A.URL_CHAT, json=A.chat_payload(cid, "iki")).status_code == 200


def test_concurrent_generation_for_same_conversation_returns_409(client):
    main = need_module(A.APP_MODULE)
    if not hasattr(main, "active_chats"):
        pytest.skip("active_chats does not exist")
    cid = create_conversation(client)
    with main.active_chats_lock:
        main.active_chats.add(cid)
    try:
        r = client.post(A.URL_CHAT, json=A.chat_payload(cid, "Merhaba"))
        assert r.status_code == 409
    finally:
        with main.active_chats_lock:
            main.active_chats.discard(cid)


def test_cors_header_present_for_frontend_origin(client):
    r = client.options(A.URL_CHAT, headers={"Origin": "http://localhost:5173",
                                            "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" in {k.lower() for k in r.headers}
