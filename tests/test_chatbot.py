"""
prepare_messages(conversation_id, new_message): reads the history from the DATABASE and
builds the role/content list sent to the model. It must NOT write to the database.
"""
import pytest

import adapter as A
from conftest import conv_id, dbf, need_func


@pytest.fixture
def prepare(db):
    return need_func(A.CHATBOT_MODULE, A.PREPARE_FUNC)


@pytest.fixture
def cid(db):
    c = conv_id(dbf("create_conv")("Bağlam testi"))
    dbf("save_message")(c, "user", "Merhaba")
    dbf("save_message")(c, "assistant", "Selam!")
    return c


def roles(msgs):
    return [m["role"] for m in msgs]


def test_new_message_is_last_and_appears_once(prepare, cid):
    out = prepare(cid, "Nasılsın?")
    assert out[-1]["role"] == "user" and out[-1]["content"] == "Nasılsın?"
    assert sum(1 for m in out if m["content"] == "Nasılsın?") == 1


def test_system_prompt_added_exactly_once_at_start(prepare, cid):
    out = prepare(cid, "Nasılsın?")
    assert roles(out).count("system") == 1
    assert out[0]["role"] == "system"


def test_history_order_is_preserved(prepare, cid):
    contents = [m["content"] for m in prepare(cid, "Yeni")]
    assert contents.index("Merhaba") < contents.index("Selam!") < contents.index("Yeni")


def test_empty_history_works(prepare, db):
    empty = conv_id(dbf("create_conv")("Boş sohbet"))
    out = prepare(empty, "İlk mesaj")
    assert roles(out) == ["system", "user"]
    assert out[-1]["content"] == "İlk mesaj"


def test_all_items_have_role_and_content(prepare, cid):
    for m in prepare(cid, "x"):
        assert {"role", "content"} <= set(m.keys())
        assert m["role"] in ("system", "user", "assistant")


def test_does_not_write_to_database(prepare, cid):
    before = len(dbf("get_messages")(cid))
    prepare(cid, "kaydedilmemeli")
    assert len(dbf("get_messages")(cid)) == before


def test_calling_twice_gives_same_result(prepare, cid):
    """It saves nothing, so two calls must give the same result (no message piles up)."""
    assert prepare(cid, "aynı") == prepare(cid, "aynı")
