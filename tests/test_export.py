import json
import unittest

from utils.export import export_conversation

MESSAGES = [
    {
        "id": 1,
        "conversation_id": 1,
        "role": "user",
        "content": "Merhaba, Python nedir?",
        "model": None,
        "created_at": "2026-12-10T10:01:00Z",
    },
    {
        "id": 2,
        "conversation_id": 1,
        "role": "assistant",
        "content": "Python bir programlama dilidir.",
        "model": "qwen2.5:3b",
        "created_at": "2026-12-10T10:01:03Z",
    },
]


class ExportConversationTests(unittest.TestCase):
    def test_txt_default_format(self):
        text = export_conversation(MESSAGES)
        self.assertIn("[2026-12-10T10:01:00Z] User:\nMerhaba, Python nedir?", text)
        self.assertIn(
            "[2026-12-10T10:01:03Z] Assistant (qwen2.5:3b):\nPython bir programlama dilidir.",
            text,
        )
        self.assertLess(text.index("User:"), text.index("Assistant"))

    def test_json_keeps_order_and_turkish_characters(self):
        data = json.loads(export_conversation(MESSAGES, "json"))
        self.assertEqual([m["role"] for m in data], ["user", "assistant"])
        self.assertEqual(data[0]["content"], "Merhaba, Python nedir?")
        self.assertNotIn("conversation_id", data[0])
        self.assertIn("ş", export_conversation(
            [{"role": "user", "content": "çalışıyor"}], "json"))

    def test_format_is_case_insensitive(self):
        self.assertEqual(export_conversation(MESSAGES, "JSON"), export_conversation(MESSAGES, ".json"))

    def test_empty_conversation(self):
        self.assertEqual(export_conversation([], "txt"), "")
        self.assertEqual(json.loads(export_conversation([], "json")), [])

    def test_missing_fields_do_not_crash(self):
        text = export_conversation([{"role": "user"}], "txt")
        self.assertEqual(text, "User:\n\n")

    def test_unsupported_format_raises(self):
        with self.assertRaises(ValueError):
            export_conversation(MESSAGES, "pdf")
        with self.assertRaises(ValueError):
            export_conversation(MESSAGES, None)

    def test_invalid_messages_raise(self):
        with self.assertRaises(ValueError):
            export_conversation("not a list", "txt")
        with self.assertRaises(ValueError):
            export_conversation(["x"], "txt")

    def test_function_does_not_modify_input(self):
        import copy
        before = copy.deepcopy(MESSAGES)
        export_conversation(MESSAGES, "json")
        export_conversation(MESSAGES, "txt")
        self.assertEqual(MESSAGES, before)


if __name__ == "__main__":
    unittest.main()