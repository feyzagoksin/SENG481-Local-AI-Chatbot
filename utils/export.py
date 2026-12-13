"""Conversation export helpers (TXT and JSON).

The functions here only build strings. They never write files; saving or
downloading the result is handled by the caller (API or frontend).
"""

import json

SUPPORTED_FORMATS = ("txt", "json")
EXPORT_FIELDS = ("id", "role", "content", "model", "created_at")
ROLE_LABELS = {"user": "User", "assistant": "Assistant", "system": "System"}


def _normalize_format(file_format) -> str:
    if not isinstance(file_format, str):
        raise ValueError("Export format must be 'txt' or 'json'.")
    normalized = file_format.strip().lower().lstrip(".")
    if normalized not in SUPPORTED_FORMATS:
        raise ValueError("Export format must be 'txt' or 'json'.")
    return normalized


def _validate_messages(messages) -> list[dict]:
    if not isinstance(messages, list) or not all(isinstance(m, dict) for m in messages):
        raise ValueError("messages must be a list of dictionaries.")
    return messages


def _to_txt(messages: list[dict]) -> str:
    blocks = []
    for message in messages:
        role = str(message.get("role") or "unknown")
        label = ROLE_LABELS.get(role, role.capitalize())
        model = message.get("model")
        if model and role == "assistant":
            label = f"{label} ({model})"
        created_at = message.get("created_at")
        header = f"[{created_at}] {label}:" if created_at else f"{label}:"
        content = str(message.get("content") or "")
        blocks.append(f"{header}\n{content}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def _to_json(messages: list[dict]) -> str:
    cleaned = [{field: message.get(field) for field in EXPORT_FIELDS} for message in messages]
    return json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n"


def export_conversation(messages: list[dict], file_format: str = "txt") -> str:
    """Serialize conversation messages.

    Args:
        messages: Messages in the shape returned by get_messages().
        file_format: "txt" or "json" (case-insensitive).

    Returns:
        The serialized conversation content as a string.

    Raises:
        ValueError: If the format is unsupported or messages are malformed.
    """
    normalized = _normalize_format(file_format)
    valid_messages = _validate_messages(messages)
    if normalized == "json":
        return _to_json(valid_messages)
    return _to_txt(valid_messages)