# LLM Integration Documentation

## 1. Overview

The LLM integration module provides communication
between the chatbot backend and locally installed
language models through Ollama.

The module supports local text generation, model
selection, conversation context, system prompts,
streaming, performance measurements, and error handling.

No external AI API is required for text generation.

## 2. Responsible Files

- backend/llm.py
- backend/model_routes.py

Branch: feature/llm

## 3. Development Environment

Hardware:
- Apple MacBook Air M2
- 8 GB RAM
- 512 GB SSD

Software:
- Python 3.12.8
- Ollama 0.40.21
- Ollama Python Client 0.6.5
- FastAPI 0.166.0
- HTTPX 0.29.0
- Pydantic 2.14.4
- Uvicorn 0.56.0

Ollama Server:
http://localhost:11434

## 4. Supported Models

| Model | Size | Quantization |
|---|---|---|
| qwen2.5:1.5b | 986 MB | Q4_K_M |
| qwen2.5:3b | 1.93 GB | Q4_K_M |
| qwen3:4b | 2.50 GB | Q4_K_M |

Recommended default model: qwen2.5:3b

Qwen3 thinking mode is experimental.

## 5. Model Installation

    ollama pull qwen2.5:1.5b
    ollama pull qwen2.5:3b
    ollama pull qwen3:4b

Check installed models:

    ollama list

## 6. Python Dependencies

    python -m pip install ollama==0.6.5 fastapi==0.166.0 httpx==0.29.0 pydantic==2.14.4 uvicorn==0.56.0

These versions were used during development.

Shared dependencies must be coordinated with
the backend developer.

## 7. Module Functions

### 7.1 list_models()

Signature:

    list_models() -> list[str]

Returns supported models that are installed locally.

Example:

    from backend.llm import list_models

    models = list_models()
    print(models)

### 7.2 generate_response()

Signature:

    generate_response(
        messages: list[dict],
        model: str,
        think: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> dict

Example:

    from backend.llm import generate_response

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant."
        },
        {
            "role": "user",
            "content": "What is Python?"
        }
    ]

    result = generate_response(
        messages,
        "qwen2.5:3b"
    )

    print(result["response"])

Return structure:

    {
        "response": "Generated answer",
        "model": "qwen2.5:3b",
        "response_time": 2.4,
        "eval_count": 35,
        "eval_duration": 2529119000
    }

Performance units:

- response_time: seconds
- eval_count: generated tokens
- eval_duration: nanoseconds

### 7.3 stream_response()

Signature:

    stream_response(
        messages: list[dict],
        model: str,
        think: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 512
    )

Returns a generator that yields text chunks.

Example:

    from backend.llm import stream_response

    messages = [
        {
            "role": "user",
            "content": "Explain Python."
        }
    ]

    for chunk in stream_response(
        messages, "qwen2.5:3b"
    ):
        print(chunk, end="", flush=True)

Streaming is implemented at the Python module level.
Backend and frontend integration is required to
provide streaming in the final user interface.

## 8. Conversation Context

Conversation history must be provided through
the messages parameter.

Supported message roles:

- system
- user
- assistant

The LLM module does not store conversation history.

Conversation history is prepared and stored by
the database and backend modules.

## 9. Error Handling

| Exception | Recommended HTTP Status |
|---|---|
| ModelNotFoundError | 404 |
| OllamaConnectionError | 503 |
| LLMTimeoutError | 504 |
| EmptyResponseError | 500 |
| ValueError | 422 |
| LLMError | 500 |

The Ollama client uses a timeout setting
of 180 seconds.

Temperature must be between 0 and 2.

max_tokens must be positive.

Thinking mode is only enabled for Qwen3.

Specific LLM exceptions must be handled before
the general LLMError exception.

## 10. Model API Endpoint

Endpoint:

    GET /api/models

Successful response:

    {
        "models": [
            "qwen3:4b",
            "qwen2.5:3b",
            "qwen2.5:1.5b"
        ]
    }

HTTP status: 200

Connection error response:

    {
        "detail": "Cannot connect to Ollama."
    }

HTTP status: 503

Backend integration:

    from backend.model_routes import router

    app.include_router(router)

The router already contains the /api prefix.

## 11. Preliminary Test Results

| Test | Result |
|---|---|
| Ollama connection | Passed |
| Installed model listing | Passed |
| Qwen2.5 1.5B generation | Passed |
| Qwen2.5 3B generation | Passed |
| Conversation context | Passed |
| Streaming generation | Passed |
| Invalid model validation | Passed |
| Invalid temperature validation | Passed |
| Empty message validation | Passed |
| Ollama connection error | Passed |
| Model API HTTP 200 | Passed |
| Model API HTTP 503 | Passed |
| Model listing timeout handling (mocked) | Passed |
| Python syntax validation | Passed |
| Git diff validation | Passed |
| Turkish instruction following | Limited |
| Qwen3 thinking control | Limited |

## 12. Preliminary Performance Measurements

| Model | Test | Time (s) | Tokens |
|---|---|---:|---:|
| Qwen2.5 3B | Short Python explanation | 6.071 | 35 |
| Qwen2.5 3B | Detailed Python explanation | 23.321 | 318 |
| Qwen2.5 3B | Context recall | 0.410 | 7 |
| Qwen2.5 1.5B | Short Python explanation | 2.619 | 25 |
| Qwen3 4B | Turkish instruction test | 56.312 | 512 |

These measurements are preliminary observations.
They are not controlled comparative benchmarks
because prompts and generation settings vary.

## 13. Known Limitations

- Small language models may produce inaccurate
  or inconsistent answers.

- Qwen2.5 3B did not consistently follow Turkish
  language instructions.

- Qwen3 sometimes produces reasoning-like text
  despite think=False.

- Qwen3 may exhaust its token budget before
  generating a final answer.

- A modified Qwen3 template was tested but did
  not resolve the observed behavior.

- Thinking mode should be treated as experimental.

- Streaming does not currently return performance
  metadata to its caller.

- The mocked timeout test verifies exception
  handling, not actual server timeout behavior.

## 14. Integration Notes

Database Developer:
Provide conversation history using the agreed
message format.

Backend Developer:
Import generate_response() and register the
model router. Handle the documented exceptions.

Frontend Developer:
Use GET /api/models to obtain available models.

Advanced Features Developer:
Use response_time, eval_count and eval_duration
for performance calculations.

Testing Developer:
Use these preliminary results to prepare
automated tests and controlled model comparisons.

Report Developer:
Use the architecture, implementation, test
results and limitations in the final report.

## 15. Development Status

Core LLM module implementation: Completed.

Preliminary module testing: Completed.

Full application integration: Pending.

Qwen3 thinking mode: Experimental.

Final system testing: Pending.


---

## Final Integration Review — December 13, 2026

### Performance Metrics Correction

The `generate_response()` function was updated to preserve
the original metric values returned by Ollama.

Previously, missing metric values were converted to zero
using `or 0`. This prevented downstream modules from
distinguishing missing data from actual zero values.

The updated behavior is:

- `None`: metric unavailable.
- `0`: actual zero value.
- Positive integer: valid measured value.

`eval_count` represents the generated token count.
`eval_duration` represents generation duration in nanoseconds.

The Backend API and Performance modules must preserve
this distinction when processing these values.

### Verification Results

- Six mock metric tests passed.
- Five real-model technical checks passed.
- Real inference with qwen2.5:3b was successful.
- Offline inference was successfully verified during
  system integration.
- Conversation context was successfully verified.

The first arithmetic test produced an incorrect answer.
A subsequent test using a system prompt and temperature
of 0.0 returned the correct answer.

Model accuracy is evaluated separately from technical
integration correctness.

### Preliminary Model Comparison

The following measurements were obtained on a MacBook
Air M2 with 8 GB RAM using the same prompt.

| Model | Response Time (s) | Tokens | Tokens/s |
|---|---:|---:|---:|
| qwen2.5:1.5b | 18.99 | 59 | 29.2 |
| qwen2.5:3b | 4.40 | 52 | 29.4 |
| qwen3:4b | 60.44 | 512 | 9.0 |

These are preliminary single-run measurements.
Model loading and caching may affect the results.

### Known Qwen3 Limitation

With Ollama version 0.40.21, qwen3:4b was observed
to generate reasoning text in the normal content field
even when `think=False` was specified.

The behavior was reproduced using direct Ollama API
requests, independently of the FastAPI backend and
frontend implementation.

Adding `/no_think` reduced reasoning output in one
test but did not eliminate the issue.

Thinking-enabled generation returned a clean final
answer in a basic arithmetic test. However, longer
reasoning sequences may exhaust the output token limit.

Therefore:

- qwen2.5:3b remains the default model.
- qwen2.5:1.5b remains the lightweight alternative.
- qwen3:4b is considered experimental.
- Thinking Mode behavior is not guaranteed to be
  consistent across all prompts.

### Streaming Support

The LLM module provides a streaming helper function.
However, the integrated application currently uses
non-streaming HTTP responses. End-to-end streaming
is not part of the verified final functionality.

## Qwen3 Thinking Output Handling

### Identified Issue

Qwen3:4b occasionally included thinking text and the closing thinking tag in its response content, even when thinking mode was disabled.

### Implemented Solution

- Introduced the `_extract_final_response()` helper function.
- Removed thinking text preceding the closing thinking tag.
- Integrated response filtering into `generate_response()` and `stream_response()`.
- Added controlled error handling for incomplete thinking responses, ambiguous token-limit termination, and empty final answers.
- Preserved existing performance metrics and Qwen2.5 model behavior.
- Buffered Qwen3 streaming responses before returning the cleaned final answer.

### Validation Results

| Test category | Result |
|---|---|
| Unit checks | 9/9 passed |
| Mock integration checks | 5/5 passed |
| Live model technical checks | 5/5 passed |
| Total technical checks | 19/19 passed |

During the live Qwen3 test with thinking mode disabled, the model successfully returned only the final answer. The thinking-enabled and streaming tests also passed.

### Remaining Limitations

- Qwen3 may still generate reasoning tokens internally, increasing response time.
- Untagged reasoning text cannot always be reliably distinguished from final answers.
- Qwen3 streaming responses are buffered before delivery, while Qwen2.5 retains incremental streaming.
- Qwen3 responses reaching the token limit without a closing thinking tag may be rejected even when they contain a partial valid answer.
- Successful technical execution does not guarantee factual accuracy.

This update supersedes earlier descriptions of Qwen3 response filtering and streaming behavior.
