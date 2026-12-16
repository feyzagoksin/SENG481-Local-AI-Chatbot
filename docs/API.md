# REST API Specification

## 1. General Information

Framework: FastAPI
Base URL: http://localhost:8000/api
Data format: JSON
Encoding: UTF-8

Status: Proposed specification - subject to team approval.

All module interfaces must follow docs/INTERFACES.md.

## 2. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check backend status |
| GET | /models | List installed supported models |
| POST | /chat | Generate an AI response |
| POST | /conversations | Create a conversation |
| GET | /conversations | List conversations |
| GET | /conversations/{id} | Retrieve conversation and messages |
| DELETE | /conversations/{id} | Delete a conversation |
| GET | /conversations/{id}/export | Download a conversation as TXT or JSON (`format` query parameter) |

## 3. Health Check

GET /api/health

Response (200):

    {
        "status": "ok"
    }

## 4. List Models

GET /api/models

Response (200):

    {
        "models": [
            "qwen2.5:1.5b",
            "qwen2.5:3b",
            "qwen3:4b"
        ]
    }

Only installed and supported models should be returned.

## 5. Create Conversation

POST /api/conversations

Request:

    {
        "title": "New Chat"
    }

Response (201):

    {
        "id": 1,
        "title": "New Chat",
        "created_at": "2026-12-10T10:00:00Z"
    }

## 6. Generate Chat Response

POST /api/chat

Request:

    {
        "conversation_id": 1,
        "message": "What is Python?",
        "model": "qwen3:4b",
        "think": false,
        "temperature": 0.7,
        "max_tokens": 512
    }

### Request Parameters

| Field | Type | Required | Default |
|---|---|---|---|
| conversation_id | integer | Yes | - |
| message | string | Yes | - |
| model | string | Yes | - |
| think | boolean | No | false |
| temperature | float | No | 0.7 |
| max_tokens | integer | No | 512 |

Response (200):

    {
        "conversation_id": 1,
        "response": "Python is a programming language.",
        "model": "qwen3:4b",
        "response_time": 2.4,
        "generated_tokens": 45,
        "tokens_per_second": 25.0
    }

Performance fields (calculated with calculate_metrics()):

- response_time: total response time in seconds
  (includes model loading and prompt processing).
- generated_tokens: number of generated tokens.
- tokens_per_second: generation speed, based on the
  model's token generation time only.

`generated_tokens` is `null` when the model does not report a token count,
and `0` when the model reports zero generated tokens.

`tokens_per_second` is `null` when the token count is unavailable or the
generation duration is missing or zero. If the model reports zero generated
tokens and a positive generation duration, `tokens_per_second` is `0.0`.

The frontend hides missing values.

### Validation Rules

- The conversation must exist.
- The message must not be empty.
- The model must be installed and supported.
- Temperature must be between 0 and 2.
- max_tokens must be a positive integer.
- Thinking mode is available only for compatible models.
- Response time is measured in seconds.

The backend manages conversation context and message storage.

## 7. List Conversations

GET /api/conversations

Response (200):

    {
        "conversations": [
            {
                "id": 1,
                "title": "New Chat",
                "created_at": "2026-12-10T10:00:00Z"
            }
        ]
    }

Conversations are returned newest first.

## 8. Retrieve Conversation

GET /api/conversations/1

Response (200):

    {
        "id": 1,
        "title": "New Chat",
        "created_at": "2026-12-10T10:00:00Z",
        "messages": [
            {
                "id": 1,
                "conversation_id": 1,
                "role": "user",
                "content": "What is Python?",
                "model": null,
                "created_at": "2026-12-10T10:01:00Z"
            },
            {
                "id": 2,
                "conversation_id": 1,
                "role": "assistant",
                "content": "Python is a programming language.",
                "model": "qwen3:4b",
                "created_at": "2026-12-10T10:01:03Z"
            }
        ]
    }

Messages are returned in chronological order.

All timestamps use UTC and ISO 8601 format.

## 9. Delete Conversation

DELETE /api/conversations/1

Response (200):

    {
        "deleted": true
    }

Deleting a conversation also deletes its messages.

## 9.1 Export Conversation

GET /api/conversations/{id}/export?format=txt

Query parameter:

| Name | Type | Required | Default |
|---|---|---|---|
| format | string (txt or json) | No | txt |

Response (200): the serialized conversation as a file download.

- txt: text/plain; charset=utf-8
- json: application/json; charset=utf-8
- The Content-Disposition header is
  attachment; filename="conversation-{id}.{format}".

Errors:

- 404: the conversation does not exist.
- 422: the format is not txt or json.

TXT example:

    [2026-12-10T10:01:00Z] User:
    Hello

    [2026-12-10T10:01:03Z] Assistant (qwen2.5:3b):
    Hi! How can I help?

JSON fields per message: id, role, content, model, created_at.

## 10. Error Handling

| Status Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Conversation created |
| 404 | Conversation or model not found |
| 409 | Generation already in progress |
| 422 | Invalid request |
| 500 | Internal server error |
| 503 | Ollama service unavailable |
| 504 | Model execution timeout |

Example error response:

    {
        "detail": "Selected model is not installed."
    }

FastAPI validation errors may return structured details.

The frontend must handle unsuccessful HTTP responses
and display appropriate error messages.

## 11. Frontend Integration

- Communicate with the backend through HTTP and JSON.
- Do not connect directly to Ollama.
- Do not access SQLite directly.
- Display loading states during response generation.
- Handle API errors.
- Make the backend URL configurable.

CORS must allow the agreed local frontend origin.

## 12. Advanced Features

Optional features:

- Streaming responses
- Performance monitoring (implemented: token metrics in the chat response)
- Conversation export (implemented: GET /conversations/{id}/export)
- Temperature control
- Maximum response length control
- Thinking mode control

Additional endpoint specifications must be agreed
between the responsible developers.

The core non-streaming chatbot must work before
optional streaming features are implemented.

## 13. API Ownership

Member 1 - LLM Integration:
- GET /api/models
- backend/model_routes.py
- backend/llm.py

Member 2 - Database and Conversation Management:
- Database operations
- Conversation context preparation

Member 3 - Backend API:
- All remaining core API endpoints
- Request and response schemas
- Router registration
- CORS and validation

Member 4 - Frontend:
- Core API integration

Member 5 - Advanced Features:
- Performance data
- Advanced controls
- Conversation export integration

Member 6 - Testing:
- API and integration testing

Member 7 - Documentation:
- Final API documentation and report coordination

## 14. Running the Backend

Run from the project root:

    python -m uvicorn backend.main:app --reload

Swagger UI:

    http://localhost:8000/docs

OpenAPI specification:

    http://localhost:8000/openapi.json

These commands will work after the required dependencies
and backend implementation are completed.

## 15. Change Management

Any changes to API endpoints, request fields or response
formats must be communicated to affected team members.

docs/API.md and docs/INTERFACES.md must remain consistent.

All developers may work in parallel using mock data
until dependent modules are implemented.