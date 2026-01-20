from pydantic import BaseModel, Field
from typing import Any
import uuid


class ChatRequest(BaseModel):
    """Request model for the chat endpoint."""

    message: str = Field(
        min_length=1,
        description="The user's message to the trip planning assistant",
    )
    conversation_id: str | None = Field(
        default=None,
        description="Optional conversation ID for continuing a conversation. "
        "If not provided, a new conversation will be started.",
    )

    def get_or_create_conversation_id(self) -> str:
        """Get the conversation ID or create a new one."""
        return self.conversation_id or str(uuid.uuid4())


class ChatResponse(BaseModel):
    """Response model for the chat endpoint."""

    response: str = Field(description="The assistant's response")
    conversation_id: str = Field(
        description="The conversation ID for continuing this conversation"
    )
    is_complete: bool = Field(
        default=False,
        description="Whether the trip plan is complete (route has been generated)"
    )


class ConversationStateResponse(BaseModel):
    """Response model for conversation state."""

    conversation_id: str
    message_count: int
    trip_context: dict[str, Any]
    tools_called: list[str]


class HealthResponse(BaseModel):
    """Response model for health check."""

    status: str
    version: str = "0.1.0"


class ErrorResponse(BaseModel):
    """Response model for errors."""

    error: str
    detail: str | None = None
