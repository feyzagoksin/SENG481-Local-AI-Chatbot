# Module Interfaces and Technical Standards

## 1. Purpose

This document defines the shared technical interfaces
between project modules to support parallel development
and successful system integration.

All developers must follow the agreed function names,
parameters, return values and data formats.

Status: Proposed technical standard - subject to team approval.

## 2. Common Technologies

- Python 3.12 (recommended)
- FastAPI
- Ollama
- SQLite
- JSON for API communication
- Frontend technology: selected by frontend developer

## 3. Supported Models

- qwen2.5:1.5b
- qwen2.5:3b
- qwen3:4b

Default model:
qwen2.5:3b

Ollama server:
http://localhost:11434

Backend server:
http://localhost:8000

## 4. Common Message Format

All messages sent to the language model must follow
this structure:

    {
        "role": "user",
        "content": "What is Python?"
    }

Supported roles:
- system
- user
- assistant

Conversation context example:

    [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "My name is Alex."},
        {"role": "assistant", "content": "Hello Alex!"},
        {"role": "user", "content": "What is my name?"}
    ]

## 5. LLM Integration Module

Responsible: Member 1
Branch: feature/llm
File: backend/llm.py

### list_models()

    def list_models() -> list[str]:

Returns the names of locally installed models supported
by the application.

Example return value:

    ["qwen2.5:1.5b", "qwen2.5:3b", "qwen3:4b"]

### generate_response()

    def generate_response(
        messages: list[dict],
        model: str,
        think: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> dict:

Parameters:
- messages: Complete conversation context.
- model: Selected Ollama model name.
- think: Enable thinking mode for compatible models.
- temperature: Response randomness.
- max_tokens: Maximum generated tokens.

Expected return format:

    {
        "response": "Python is a programming language.",
        "model": "qwen3:4b",
        "response_time": 2.4,
        "eval_count": 45,
        "eval_duration": 1800000000
    }


response_time is measured in seconds.

#### Performance Metric Contract

- `eval_count` (int | None): Number of generated tokens.
- `eval_duration` (int | None): Token generation duration in nanoseconds.
- `None` represents an unavailable metric.
- `0` represents an actual zero value.
- Positive integers represent valid measurements.

Missing values must not be converted to zero.
Actual zero values must not be converted to None.

Downstream modules must preserve this distinction.

Thinking mode must only be passed to compatible models.
max_tokens must be mapped to Ollama's num_predict option.

### stream_response()

    def stream_response(
        messages: list[dict],
        model: str,
        think: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 512
    ):

Yields generated answer text chunks.

Streaming is an additional feature.
The standard non-streaming response must work first.

### Model Routes

File: backend/model_routes.py

Implement:

    GET /api/models

Expected response:

    {
        "models": [
            "qwen2.5:1.5b",
            "qwen2.5:3b",
            "qwen3:4b"
        ]
    }

Expose a FastAPI APIRouter named router.
Coordinate router registration with Member 3.

## 6. Database Module

Responsible: Member 2
Branch: feature/database
File: database/db_manager.py

Database location:

    data/chatbot.db

The data directory must be created automatically
if it does not exist.

### Database Tables

Table: conversations

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key |
| title | TEXT | Conversation title |
| created_at | TEXT | Creation timestamp |

Table: messages

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key |
| conversation_id | INTEGER | Foreign key |
| role | TEXT | User or assistant |
| content | TEXT | Message content |
| model | TEXT | Model name, nullable |
| created_at | TEXT | Creation timestamp |

Enable SQLite foreign key enforcement.

Deleting a conversation must also delete its messages.

Use UTC timestamps in ISO 8601 format.

### init_db()

    def init_db() -> None:

Creates the database and required tables.

### create_conversation()

    def create_conversation(
        title: str = "New Chat"
    ) -> int:

Returns the new conversation ID.

### save_message()

    def save_message(
        conversation_id: int,
        role: str,
        content: str,
        model: str | None = None
    ) -> int:

Stores a message and returns its ID.

### get_messages()

    def get_messages(
        conversation_id: int
    ) -> list[dict]:

Returns messages in chronological order.

Example:

    [
        {
            "id": 1,
            "conversation_id": 1,
            "role": "user",
            "content": "Hello",
            "model": null,
            "created_at": "2026-12-10T10:00:00Z"
        }
    ]

### get_conversations()

    def get_conversations() -> list[dict]:

Returns available conversations, newest first.

Example:

    [
        {
            "id": 1,
            "title": "Python Questions",
            "created_at": "2026-12-10T10:00:00Z"
        }
    ]

### get_conversation()

    def get_conversation(
        conversation_id: int
    ) -> dict | None:

Returns conversation metadata or None if not found.

### delete_conversation()

    def delete_conversation(
        conversation_id: int
    ) -> bool:

Returns True if deleted successfully.
Returns False if the conversation does not exist.

## 7. Conversation Management Module

Responsible: Member 2
Branch: feature/database
File: backend/chatbot.py

### prepare_messages()

    def prepare_messages(
        conversation_id: int,
        user_message: str,
        system_prompt: str = "You are a helpful assistant."
    ) -> list[dict]:

Responsibilities:
- Retrieve previous messages from the database.
- Add the system prompt.
- Convert stored messages into the common message format.
- Append the new user message exactly once.
- Return the prepared conversation context.

This function must not generate AI responses
or save new messages.

## 8. Backend API Module

Responsible: Member 3
Branch: feature/backend

Files:
- backend/main.py
- backend/schemas.py
- backend/config.py

Framework: FastAPI

### Required Endpoints

| Method | Endpoint |
|---|---|
| GET | /api/health |
| GET | /api/models |
| POST | /api/chat |
| POST | /api/conversations |
| GET | /api/conversations |
| GET | /api/conversations/{id} |
| DELETE | /api/conversations/{id} |

The models endpoint is implemented by Member 1
and registered by Member 3.

### Chat Request

POST /api/chat

    {
        "conversation_id": 1,
        "message": "What is Python?",
        "model": "qwen3:4b",
        "think": false,
        "temperature": 0.7,
        "max_tokens": 512
    }

Required fields:
- conversation_id
- message
- model

Optional fields:
- think (default: false)
- temperature (default: 0.7)
- max_tokens (default: 512)

### Chat Response

    {
        "conversation_id": 1,
        "response": "Python is a programming language.",
        "model": "qwen3:4b",
        "response_time": 2.4,
        "generated_tokens": 45,
        "tokens_per_second": 25.0
    }

generated_tokens and tokens_per_second are null when the
model does not report them.

### Export Endpoint

GET /api/conversations/{id}/export?format=txt|json

Returns the output of export_conversation() as a file
download. Returns 404 for a missing conversation and 422
for an unsupported format.

### Health Response

GET /api/health

    {
        "status": "ok"
    }

### Create Conversation

POST /api/conversations

Request:

    {
        "title": "New Chat"
    }

Response:

    {
        "id": 1,
        "title": "New Chat",
        "created_at": "2026-12-10T10:00:00Z"
    }

### List Conversations

GET /api/conversations

Response:

    {
        "conversations": [
            {
                "id": 1,
                "title": "New Chat",
                "created_at": "2026-12-10T10:00:00Z"
            }
        ]
    }

### Retrieve Conversation

GET /api/conversations/1

Response:

    {
        "id": 1,
        "title": "New Chat",
        "created_at": "2026-12-10T10:00:00Z",
        "messages": []
    }

### Delete Conversation

DELETE /api/conversations/1

Response:

    {
        "deleted": true
    }

### Message Processing Workflow

1. Validate the request.
2. Check conversation existence.
3. Check model availability.
4. Prepare conversation context.
5. Call generate_response().
6. Save user and assistant messages together
   after successful generation.
7. Calculate optional performance metrics.
8. Return the JSON response.

Prevent duplicate messages and concurrent generation
within the same conversation.

### HTTP Status Codes

- 200: Successful request.
- 201: Conversation created.
- 404: Conversation or selected model not found.
- 409: Another generation is already in progress.
- 422: Invalid request data.
- 500: Internal server error.
- 503: Ollama service unavailable.
- 504: Model execution timeout.

Error response example:

    {
        "detail": "Selected model is not installed."
    }

### Backend Execution

Run from the project root:

    python -m uvicorn backend.main:app --reload

Swagger documentation:

    http://localhost:8000/docs

## 9. Frontend Module

Responsible: Member 4
Branch: feature/frontend
Directory: frontend/

Frontend technology is flexible.

Requirements:
- Communicate with the backend through HTTP.
- Use the agreed JSON request and response formats.
- Display user and assistant messages.
- Manage conversation selection.
- Display loading and error states.
- Support new and delete conversation actions.
- Coordinate advanced components with Member 5.

The frontend must not directly access Ollama
or the SQLite database.

Mock responses may be used during development.

The backend base URL must be configurable.

## 10. Performance Module

Responsible: Member 5
Branch: feature/extras
File: utils/performance.py

### calculate_metrics()

    def calculate_metrics(
    response_time: float,
    eval_count: int | None,
    eval_duration: int | None
) -> dict:

Expected return format:

    {
        "response_time": 2.4,
        "generated_tokens": 45,
        "tokens_per_second": 25.0
    }

Token generation speed:

    tokens_per_second =
        eval_count / (eval_duration / 1_000_000_000)


If eval_duration is zero or unavailable (None),
tokens_per_second must be returned as None.

If eval_count is unavailable (None),
generated_tokens and tokens_per_second must be None.

If eval_count is zero and eval_duration is positive,
generated_tokens and tokens_per_second must be zero.

The Backend API must pass metric values without
converting zero to None or None to zero.


### export_conversation()

File: utils/export.py

    def export_conversation(
        messages: list[dict],
        file_format: str = "txt"
    ) -> str:

Supported formats:
- txt
- json

Returns the serialized conversation content.

The function must not write files automatically.

### Advanced Frontend Components

Coordinate component paths with Member 4.

Responsibilities:
- Model selection interface.
- Thinking mode control.
- Temperature settings.
- Maximum response length settings.
- Performance information display.
- Conversation export controls.

Advanced API fields and export endpoints must be
agreed with Member 3 before implementation.

## 11. Testing and Evaluation

Responsible: Member 6
Branch: feature/testing
Directory: tests/

Expected test files:

- test_llm.py
- test_chatbot.py
- test_database.py
- test_api.py
- test_performance.py (new file)

Testing requirements:
- Function input and output validation.
- Conversation creation and deletion.
- Message storage and retrieval.
- Conversation context preparation.
- API response structure.
- Error handling.
- Model availability.
- Offline model execution.
- Performance calculations.
- Complete system integration.

Evaluate all three models using the same prompts
and comparable generation settings.

Record:
- Model name.
- Test prompt.
- Generated response.
- Response time.
- Response quality.
- Context retention.
- Instruction-following performance.
- Hardware and test settings.

Automated tests should use temporary databases and
mock LLM responses where appropriate.

Real model evaluations should be conducted separately.

## 12. Documentation Requirements

Responsible: Member 7
Branch: docs/report
Directory: docs/

The final documentation must describe:
- Actual implemented system architecture.
- Module responsibilities.
- Technologies and tools.
- API communication.
- Database structure.
- Model comparison.
- Testing methodology and results.
- Limitations and future improvements.

All technical developers must provide documentation
for their own implementations.

## 13. Shared Development Rules

- Use the assigned branch.
- Follow the agreed interfaces.
- Use meaningful function and variable names.
- Do not change shared interfaces without team approval.
- Keep module responsibilities separate.
- Do not hardcode personal file paths.
- Do not commit local databases or model files.
- Do not commit secrets or personal information.
- Test modules before opening pull requests.
- Coordinate changes to shared files.
- Do not push development changes directly to main.

## 14. Integration Priority

1. LLM and database modules.
2. Backend API.
3. Core frontend integration.
4. Advanced features.
5. Full system testing.
6. Final documentation and demonstration.

All members may develop in parallel.

The integration order does not require members
to wait before starting their assigned tasks.

## 15. Change Management

This document is the proposed shared technical contract.

All interface changes must be discussed with affected
developers and reflected in the relevant documentation.

The core chatbot must be functional before optional
features are prioritized.