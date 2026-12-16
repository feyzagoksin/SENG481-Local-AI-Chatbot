from contextlib import asynccontextmanager
from threading import Lock
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware

from backend.chatbot import prepare_messages
from backend.config import CORS_ORIGINS
from backend.llm import (
    LLMError,
    LLMTimeoutError,
    ModelNotFoundError,
    OllamaConnectionError,
    generate_response,
)
from backend.model_routes import router as model_router
from backend.schemas import ChatRequest, CreateConversationRequest
from database.db_manager import (
    create_conversation,
    delete_conversation,
    get_conversation,
    get_conversations,
    get_messages,
    init_db,
    save_message_pair,
)
from utils.export import export_conversation
from utils.performance import calculate_metrics


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Local AI Chatbot", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)
app.include_router(model_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/conversations", status_code=201)
def new_conversation(request: CreateConversationRequest):
    conversation_id = create_conversation(request.title)
    return get_conversation(conversation_id)


@app.get("/api/conversations")
def list_conversations():
    return {"conversations": get_conversations()}


@app.get("/api/conversations/{conversation_id}")
def read_conversation(conversation_id: int):
    conversation = get_conversation(conversation_id)

    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    return {
        **conversation,
        "messages": get_messages(conversation_id),
    }


@app.get("/api/conversations/{conversation_id}/export")
def export_conversation_endpoint(
    conversation_id: int,
    file_format: Literal["txt", "json"] = Query("txt", alias="format"),
):
    conversation = get_conversation(conversation_id)

    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    content = export_conversation(get_messages(conversation_id), file_format)
    media_type = "application/json" if file_format == "json" else "text/plain"

    return Response(
        content=content,
        media_type=f"{media_type}; charset=utf-8",
        headers={
            "Content-Disposition": (
                f'attachment; filename="conversation-{conversation_id}.{file_format}"'
            )
        },
    )


active_chats: set[int] = set()
active_chats_lock = Lock()


@app.post("/api/chat")
def send_message(request: ChatRequest):
    conversation_id = request.conversation_id

    with active_chats_lock:
        if conversation_id in active_chats:
            raise HTTPException(409, "A response is already being generated.")
        active_chats.add(conversation_id)

    try:
        if get_conversation(conversation_id) is None:
            raise HTTPException(404, "Conversation not found.")

        messages = prepare_messages(conversation_id, request.message)

        try:
            result = generate_response(
                messages=messages,
                model=request.model,
                think=request.think,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            )
        except ModelNotFoundError as error:
            raise HTTPException(404, str(error)) from error
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except OllamaConnectionError as error:
            raise HTTPException(503, str(error)) from error
        except LLMTimeoutError as error:
            raise HTTPException(504, str(error)) from error
        except LLMError as error:
            raise HTTPException(
                500, "The model could not generate a response."
            ) from error

        save_message_pair(
            conversation_id=conversation_id,
            user_content=request.message,
            assistant_content=result["response"],
            model=result["model"],
        )

        metrics = calculate_metrics(
            response_time=result["response_time"],
            eval_count=result.get("eval_count"),
            eval_duration=result.get("eval_duration"),
        )

        return {
            "conversation_id": conversation_id,
            "response": result["response"],
            "model": result["model"],
            "response_time": metrics["response_time"],
            "generated_tokens": metrics["generated_tokens"],
            "tokens_per_second": metrics["tokens_per_second"],
        }
    finally:
        with active_chats_lock:
            active_chats.remove(conversation_id)


@app.delete("/api/conversations/{conversation_id}")
def remove_conversation(conversation_id: int):
    with active_chats_lock:
        if conversation_id in active_chats:
            raise HTTPException(409, "A response is already being generated.")

        deleted = delete_conversation(conversation_id)

    if not deleted:
        raise HTTPException(404, "Conversation not found.")

    return {"deleted": True}