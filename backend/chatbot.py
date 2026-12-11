from pathlib import Path

from database.db_manager import DEFAULT_DB_PATH, get_messages


def prepare_messages(
    conversation_id: int,
    user_message: str,
    system_prompt: str = "You are a helpful assistant.",
    db_path: Path | str = DEFAULT_DB_PATH,
) -> list[dict]:
    """Build LLM-ready message list from stored history plus system and new user prompt.

    Does not write to the database and does not invoke the LLM.
    """
    history = get_messages(conversation_id, db_path=db_path)

    messages: list[dict] = [{"role": "system", "content": system_prompt}]
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})
    return messages