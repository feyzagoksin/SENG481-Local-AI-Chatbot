"""Tests for the database functions (member 2's work), using a temporary DB."""
import adapter as A  # noqa: F401
from conftest import conv_id, dbf


def test_init_db_creates_file_and_is_repeatable(db, tmp_path):
    # calling init_db a second time must not raise
    dbf("init")()
    assert any(p.suffix == ".db" for p in tmp_path.rglob("*")), "DB file was not created"


def test_create_and_get_conversation(db):
    cid = conv_id(dbf("create_conv")("Deneme sohbeti"))
    assert cid is not None
    assert dbf("get_conv")(cid) is not None


def test_list_conversations(db):
    assert len(dbf("list_convs")()) == 0
    dbf("create_conv")("A")
    dbf("create_conv")("B")
    assert len(dbf("list_convs")()) == 2


def test_messages_are_saved_and_returned_in_order(db):
    cid = conv_id(dbf("create_conv")("Sıra testi"))
    dbf("save_message")(cid, "user", "birinci")
    dbf("save_message")(cid, "assistant", "ikinci")
    dbf("save_message")(cid, "user", "üçüncü")
    msgs = dbf("get_messages")(cid)
    contents = [m["content"] if isinstance(m, dict) else m[-1] for m in msgs]
    assert len(msgs) == 3
    assert [c for c in contents if c in ("birinci", "ikinci", "üçüncü")] == ["birinci", "ikinci", "üçüncü"]


def test_turkish_characters_survive_roundtrip(db):
    cid = conv_id(dbf("create_conv")("Türkçe"))
    text = "Çığ düştü; şöyle güzel bir İstanbul akşamı 🌙"
    dbf("save_message")(cid, "user", text)
    msgs = dbf("get_messages")(cid)
    first = msgs[0]["content"] if isinstance(msgs[0], dict) else msgs[0][-1]
    assert first == text


def test_delete_conversation_removes_its_messages(db):
    cid = conv_id(dbf("create_conv")("Silinecek"))
    dbf("save_message")(cid, "user", "merhaba")
    dbf("delete_conv")(cid)
    ids = [conv_id(c) if isinstance(c, dict) else c[0] for c in dbf("list_convs")()]
    assert cid not in ids
    # The linked messages must be gone too (an error or an empty list are both acceptable)
    try:
        remaining = dbf("get_messages")(cid)
    except Exception:
        remaining = []
    assert not remaining


def test_deleting_one_conversation_keeps_the_others(db):
    a = conv_id(dbf("create_conv")("A"))
    b = conv_id(dbf("create_conv")("B"))
    dbf("save_message")(b, "user", "kalmalı")
    dbf("delete_conv")(a)
    assert len(dbf("get_messages")(b)) == 1


def test_get_nonexistent_conversation_is_handled(db):
    # Invalid ID: either None/empty is returned or a meaningful error is raised; no raw SQL crash
    try:
        assert not dbf("get_conv")(999999)
    except (ValueError, KeyError, LookupError):
        pass


def test_empty_history_returns_empty(db):
    cid = conv_id(dbf("create_conv")("Boş"))
    assert list(dbf("get_messages")(cid)) == []


def test_save_message_to_nonexistent_conversation_does_not_corrupt(db):
    try:
        dbf("save_message")(999999, "user", "kayıp")
    except Exception:
        pass  # raising is fine; what matters is that no stray record is created
    assert len(dbf("list_convs")()) == 0
