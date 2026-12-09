from fastapi import APIRouter, HTTPException

from backend.llm import (
    list_models,
    OllamaConnectionError,
    LLMTimeoutError,
    LLMError
)


router = APIRouter(prefix="/api", tags=["Models"])


@router.get("/models")
def get_models():
    try:
        return {
            "models": list_models()
        }

    except OllamaConnectionError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    except LLMTimeoutError as error:
        raise HTTPException(
            status_code=504,
            detail=str(error)
        ) from error

    except LLMError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error
