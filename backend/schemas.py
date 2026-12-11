from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class CreateConversationRequest(BaseModel):
    title: str = "New Chat"

NonBlankText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ChatRequest(BaseModel):
    conversation_id: int = Field(gt=0, strict=True)
    message: NonBlankText
    model: NonBlankText
    think: bool = False
    temperature: float = Field(default=0.7, ge=0, le=2)
    max_tokens: int = Field(default=512, gt=0, strict=True)