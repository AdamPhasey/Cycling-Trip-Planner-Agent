from fastapi import APIRouter, HTTPException
from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    ConversationStateResponse,
    HealthResponse,
    ErrorResponse,
)
from src.agent import orchestrator

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="healthy")


@router.post(
    "/chat",
    response_model=ChatResponse,
    responses={500: {"model": ErrorResponse}},
)
async def chat(request: ChatRequest):
    """
    Send a message to the cycling trip planner assistant.

    - If `conversation_id` is not provided, a new conversation is started.
    - If `conversation_id` is provided, the conversation continues.

    The assistant will gather trip requirements and provide detailed
    day-by-day cycling itineraries.
    """
    conversation_id = request.get_or_create_conversation_id()

    try:
        response = orchestrator.chat(conversation_id, request.message)

        # Check if trip plan is complete (route tool has been called)
        state = orchestrator.get_conversation_state(conversation_id)
        tools_called = state.get("tools_called", [])
        is_complete = "get_route" in tools_called

        return ChatResponse(
            response=response,
            conversation_id=conversation_id,
            is_complete=is_complete,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}",
        )


@router.get(
    "/conversation/{conversation_id}",
    response_model=ConversationStateResponse,
    responses={404: {"model": ErrorResponse}},
)
async def get_conversation_state(conversation_id: str):
    """Get the current state of a conversation."""
    try:
        state = orchestrator.get_conversation_state(conversation_id)
        return ConversationStateResponse(**state)
    except Exception as e:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation not found: {str(e)}",
        )


@router.delete(
    "/conversation/{conversation_id}",
    responses={404: {"model": ErrorResponse}},
)
async def delete_conversation(conversation_id: str):
    """Delete a conversation and its state."""
    deleted = orchestrator.clear_conversation(conversation_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )
    return {"message": "Conversation deleted"}
