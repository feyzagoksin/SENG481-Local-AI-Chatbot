import ollama
import httpx
import time


SUPPORTED_MODELS = [
    "qwen2.5:1.5b",
    "qwen2.5:3b",
    "qwen3:4b"
]

THINKING_MODELS = ["qwen3:4b"]

client = ollama.Client(
    host="http://localhost:11434",
    timeout=180.0
)


class LLMError(Exception):
    pass


class ModelNotFoundError(LLMError):
    pass


class OllamaConnectionError(LLMError):
    pass


class LLMTimeoutError(LLMError):
    pass


class EmptyResponseError(LLMError):
    pass


def _extract_final_response(
    content: str,
    model: str,
    done_reason: str | None = None
) -> str:
    """Extract the final answer from an LLM response."""

    content = (content or "").strip()

    if model in THINKING_MODELS:
        if "</think>" in content:
            content = content.rsplit("</think>", 1)[1].strip()

        elif done_reason == "length":
            raise EmptyResponseError(
                "The model reached the token limit before "
                "producing a confirmed final answer."
            )

        if "<think>" in content:
            raise EmptyResponseError(
                "The model did not complete its thinking process."
            )

    if not content:
        raise EmptyResponseError(
            "The model did not produce a final answer."
        )

    return content


def list_models() -> list[str]:
    try:
        installed_models = client.list().models

        return [
            model.model
            for model in installed_models
            if model.model in SUPPORTED_MODELS
        ]

    except httpx.TimeoutException as error:
        raise LLMTimeoutError(
            "Ollama request timed out."
        ) from error

    except (ConnectionError, httpx.NetworkError) as error:
        raise OllamaConnectionError(
            "Cannot connect to Ollama."
        ) from error

    except ollama.ResponseError as error:
        raise LLMError(str(error)) from error


def generate_response(
    messages: list[dict],
    model: str,
    think: bool = False,
    temperature: float = 0.7,
    max_tokens: int = 512
) -> dict:

    if model not in SUPPORTED_MODELS:
        raise ModelNotFoundError(
            f"Unsupported model: {model}"
        )

    if not messages:
        raise ValueError("Messages cannot be empty.")

    if not 0 <= temperature <= 2:
        raise ValueError(
            "Temperature must be between 0 and 2."
        )

    if max_tokens <= 0:
        raise ValueError(
            "max_tokens must be positive."
        )

    if think and model not in THINKING_MODELS:
        raise ValueError(
            "This model does not support thinking mode."
        )

    if model not in list_models():
        raise ModelNotFoundError(
            f"Model is not installed: {model}"
        )

    options = {
        "temperature": temperature,
        "num_predict": max_tokens
    }

    try:
        start_time = time.perf_counter()

        if model in THINKING_MODELS:
            result = client.chat(
                model=model,
                messages=messages,
                think=think,
                options=options,
                stream=False
            )
        else:
            result = client.chat(
                model=model,
                messages=messages,
                options=options,
                stream=False
            )

        response_time = time.perf_counter() - start_time

        content = _extract_final_response(
            content=result.message.content or "",
            model=model,
            done_reason=getattr(result, "done_reason", None)
)

        return {
            "response": content,
            "model": model,
            "response_time": round(response_time, 3),
            "eval_count": result.eval_count ,
            "eval_duration": result.eval_duration
        }

    except httpx.TimeoutException as error:
        raise LLMTimeoutError(
            "Model generation timed out."
        ) from error

    except (ConnectionError, httpx.NetworkError) as error:
        raise OllamaConnectionError(
            "Cannot connect to Ollama."
        ) from error

    except ollama.ResponseError as error:
        if error.status_code == 404:
            raise ModelNotFoundError(
                f"Model not found: {model}"
            ) from error

        raise LLMError(str(error)) from error

def stream_response(
    messages: list[dict],
    model: str,
    think: bool = False,
    temperature: float = 0.7,
    max_tokens: int = 512
):
    if model not in SUPPORTED_MODELS:
        raise ModelNotFoundError(
            f"Unsupported model: {model}"
        )

    if not messages:
        raise ValueError("Messages cannot be empty.")

    if not 0 <= temperature <= 2:
        raise ValueError(
            "Temperature must be between 0 and 2."
        )

    if max_tokens <= 0:
        raise ValueError("max_tokens must be positive.")

    if think and model not in THINKING_MODELS:
        raise ValueError(
            "This model does not support thinking mode."
        )

    if model not in list_models():
        raise ModelNotFoundError(
            f"Model is not installed: {model}"
        )

    options = {
        "temperature": temperature,
        "num_predict": max_tokens
    }

    try:
        if model in THINKING_MODELS:
            response = client.chat(
                model=model,
                messages=messages,
                think=think,
                options=options,
                stream=True
            )
        else:
            response = client.chat(
                model=model,
                messages=messages,
                options=options,
                stream=True
            )
        has_content = False
        buffer = []
        done_reason = None

        for chunk in response:
            content = chunk.message.content

            if getattr(chunk, "done_reason", None):
                done_reason = chunk.done_reason

            if content:
                if model in THINKING_MODELS:
                    buffer.append(content)
                else:
                    has_content = True
                    yield content

        if model in THINKING_MODELS:
            content = _extract_final_response(
                content="".join(buffer),
                model=model,
                done_reason=done_reason
            )

            has_content = True
            yield content

        if not has_content:
            raise EmptyResponseError(
                "The model did not produce a final answer."
            )


    except httpx.TimeoutException as error:
        raise LLMTimeoutError(
            "Model generation timed out."
        ) from error

    except (ConnectionError, httpx.NetworkError) as error:
        raise OllamaConnectionError(
            "Cannot connect to Ollama."
        ) from error

    except ollama.ResponseError as error:
        if error.status_code == 404:
            raise ModelNotFoundError(
                f"Model not found: {model}"
            ) from error

        raise LLMError(str(error)) from error
