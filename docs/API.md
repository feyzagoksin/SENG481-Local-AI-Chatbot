# API Specification

## Status

Draft - subject to team approval.

## Base URL

http://localhost:8000/api

## Data Format

JSON

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check backend status |
| GET | /models | List installed AI models |
| POST | /chat | Send a message to the AI |
| GET | /conversations | List conversations |
| POST | /conversations | Create a conversation |
| GET | /conversations/{id} | Retrieve a conversation |
| DELETE | /conversations/{id} | Delete a conversation |

## Chat Request Example

POST /api/chat

    {
        "conversation_id": 1,
        "message": "What is Python?",
        "model": "qwen3:4b",
        "think": false
    }

## Chat Response Example

    {
        "conversation_id": 1,
        "response": "Python is a programming language.",
        "model": "qwen3:4b",
        "response_time": 2.4
    }

## Error Response Example

    {
        "detail": "The selected model is not installed."
    }

## General Rules

- Requests and responses use JSON.
- Conversation IDs identify separate chat sessions.
- Conversation context is managed by the backend.
- Response time is measured in seconds.
- Thinking mode is available only for compatible models.
- The backend communicates with Ollama.
- The backend manages conversation storage.
- The frontend handles user interaction.

## Integration Notes

CORS configuration will be defined according to
the selected frontend technology.

Detailed request schemas, validation rules and
HTTP status codes will be finalized before implementation.
