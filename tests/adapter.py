"""
ADAPTER FILE: this is where the tests learn how to call your teammates' code.

I wrote the tests against the names in docs/INTERFACES.md and docs/API.md.
If a real name differs, do NOT edit the test files; just fix the names here.

If something is not written yet (module/function missing), the related test is
SKIPPED instead of failing.
"""

# ---- Database (database/db_manager.py) -------------------------------------
DB_MODULE = "database.db_manager"
DB_FUNCS = {
    "init":         "init_db",
    "create_conv":  "create_conversation",   # (title) -> id or dict
    "list_convs":   "get_conversations",     # () -> list
    "get_conv":     "get_conversation",      # (id) -> dict/None
    "delete_conv":  "delete_conversation",   # (id)
    "save_message": "save_message",          # (conversation_id, role, content)
    "get_messages": "get_messages",          # (conversation_id) -> ordered list
}
# Name of the variable holding the DB file path (if any). Tests redirect it to a temp file.
DB_PATH_VARIABLE = "DB_PATH"

# ---- Chat logic (backend/chatbot.py) ---------------------------------------
CHATBOT_MODULE = "backend.chatbot"
PREPARE_FUNC = "prepare_messages"   # (conversation_id, new_message) -> [{"role","content"}]

# ---- LLM (backend/llm.py) --------------------------------------------------
LLM_MODULE = "backend.llm"
LLM_LIST_MODELS = "list_models"
LLM_GENERATE = "generate_response"
EXPECTED_MODELS = ["qwen2.5:1.5b", "qwen2.5:3b", "qwen3:4b"]

# ---- Backend API (backend/main.py) ----------------------------------------
APP_MODULE = "backend.main"
APP_NAME = "app"
URL_HEALTH = "/api/health"
URL_MODELS = "/api/models"
URL_CHAT = "/api/chat"
URL_CONVERSATIONS = "/api/conversations"           # GET list, POST create
URL_CONVERSATION = "/api/conversations/{id}"       # GET one, DELETE
URL_EXPORT = "/api/conversations/{id}/export"      # GET ?format=txt|json


class _FakeResult(dict):
    """Returns None for keys the real code expects but we did not provide (so tests do not crash)."""
    def __missing__(self, key):
        return None


# What the fake generate_response returns (mirror the real return value):
FAKE_LLM_RESULT = _FakeResult({
    "response": "Sahte yanıt",   # backend/main.py reads result["response"]
    "model": "qwen2.5:3b",        # backend/main.py reads result["model"]
    "thinking": None,
    "metrics": {"tokens_per_second": 10.0, "output_tokens": 5},
})

# Error classes in backend/llm.py and the HTTP status main.py maps them to
LLM_ERROR_STATUS = [
    ("OllamaConnectionError", 503),
    ("ModelNotFoundError", 404),
    ("LLMTimeoutError", 504),
    ("LLMError", 500),
    ("EmptyResponseError", 500),   # new: model produced no final answer (e.g. thinking used the whole token budget)
]


def chat_payload(conversation_id, message, model="qwen2.5:3b"):
    """Request body sent to /api/chat (adjust to docs/API.md if needed)."""
    return {"conversation_id": conversation_id, "message": message, "model": model}


# Fake result that carries Ollama-style timing data (100 tokens in 2 seconds = 50 tokens/s)
def fake_result_with_metrics():
    return _FakeResult({
        "response": "Sahte yanıt", "model": "qwen2.5:3b", "thinking": None,
        "response_time": 2.5, "eval_count": 100, "eval_duration": 2_000_000_000,
    })


# NOTE: utils/performance.py and utils/export.py are covered by member 5's own unit tests
# (tests/test_performance.py, tests/test_export.py); pytest runs those as well.
