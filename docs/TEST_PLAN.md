# Test Plan (Task 6, branch feature/testing)

This document covers the manual tests (offline operation, end-to-end flows) and the bug report template.
The automated tests live in `tests/`: run them with `python -m pytest tests -v`

## 1. Automated tests
| File | What it tests | Needs a real Ollama? |
| --- | --- | --- |
| tests/test_database.py | Saving chats/messages, ordering, deletion, Turkish characters, invalid IDs | No (temporary DB) |
| tests/test_llm_offline.py | backend/llm.py with a fake Ollama client: input validation, think flag forwarding, empty answer → EmptyResponseError, known qwen3 reasoning-leak bug (xfail) | No |
| tests/test_chatbot.py | prepare_messages(): history read from DB, system prompt added once, order, no DB writes | No |
| tests/test_api.py | Endpoints, validation, 404, LLM error → HTTP status mapping (503/404/504/500/422; an empty model answer also gives 500), no half-saved chats, 409 on concurrent requests, context sent to model, performance fields (generated_tokens, tokens_per_second), export endpoint (txt/json, 404, 422), CORS | No (LLM is mocked) |
| tests/test_performance.py, tests/test_export.py | calculate_metrics and export_conversation (15 unit tests written by member 5; pytest runs them too) | No |
| tests/test_llm_live.py | Real model list, response, metrics, unknown-model error | Yes → `pytest --live` |

Skipped tests are not failures: they mean the related module is not pushed yet (e.g. `utils/`) or a real Ollama is required.

## 2. Offline operation test (MANUAL)
Goal: "After the first setup, local model inference must work without internet."
1. With internet on, verify the models are downloaded: `ollama list` (all 3 models must appear).
2. Start the backend and frontend; hold a chat to confirm everything works.
3. TURN OFF the internet (Wi-Fi off / airplane mode / unplug the cable). Try opening a website in the browser and confirm it fails (this is your evidence).
4. Restart the application (backend + Ollama) and send a new message. Repeat for each of the three models.
5. Expected: a reply arrives. Take a screenshot (the Wi-Fi-off icon and the working chat in the same frame).
6. Starting the app FROM SCRATCH while offline must also work (it must not need any pip/npm download).

| Model | Replied while offline? | Notes | Screenshot file |
| --- | --- | --- | --- |
| qwen2.5:1.5b | | | |
| qwen2.5:3b | | | |
| qwen3:4b | | | |

## 3. End-to-end (E2E) user flows (MANUAL)
Try each row in a real browser; fill in the result column (✓ / ✗ + a note).
| # | Flow | Expected | Result |
| --- | --- | --- | --- |
| E1 | Open the app | UI loads, no errors | |
| E2 | Start a new chat, type "Merhaba" | Loading indicator, then a reply | |
| E3 | In a second message, ask about info from the first (e.g. "What is my name?") | The model remembers the context | |
| E4 | Refresh the page (F5) | Chat history stays in the list | |
| E5 | Stop and restart the backend | Old chats are still there (persistent history) | |
| E6 | Delete a chat | It disappears from the list and does not return after a refresh | |
| E7 | Switch model (each of the 3 models) | The reply comes from the selected model | |
| E8 | Stop Ollama, send a message | A clear error message; the UI does not crash; no half-saved record | |
| E9 | Send an empty message | It is not sent / a warning is shown | |
| E10 | Very long message (≈2000 characters) | Processed without errors | |
| E11 | Turkish characters + emoji (çğışöü 😀) | Displayed correctly and unchanged in the history | |
| E12 | Send two messages quickly one after another | The second request is blocked or queued; no duplicate records | |
| E13 | Export (TXT and JSON) | A file downloads; content matches the chat | |
| E14 | Performance metrics | Time, tokens and tokens/s are shown | |
| E15 | Phone-width window (≈375px) | The UI does not break (responsive) | |
| E16 | Start a chat with a long first message (> 47 characters, containing the word "tuple" near the end), then search the chat list for "tuple" | The chat is found (known issue: the title is stored cut at 47 characters + "…", so cut-off words are not searchable; reported by member 7) | |

## 4. Bug report template (open as a GitHub Issue)
Title: `[BUG][module] short description`, e.g. `[BUG][backend] Empty message returns 500`
```
**Owner (member / module):** (@username)
**Steps to reproduce:** 1) ... 2) ...
**Expected:**
**Actual:** (error text or screenshot)
**Environment:** operating system, model, branch, commit
**Severity:** Critical (app crashes) / Medium / Low
```

## 5. Bug tracking table
| # | Date | Module (owner) | Summary | Status | Fix verified? |
| --- | --- | --- | --- | --- | --- |
| 1 | | | | Open | |
