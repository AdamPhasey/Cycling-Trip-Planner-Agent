from pydantic import BaseModel, Field
from typing import Any
from datetime import date
from enum import Enum


class Role(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class Message(BaseModel):
    """A message in the conversation."""

    role: Role
    content: str | list[dict[str, Any]]


class TripContext(BaseModel):
    """Extracted context about the cycling trip being planned."""

    start_location: str | None = None
    end_location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    num_days: int | None = None
    fitness_level: str | None = None  # beginner, intermediate, advanced
    daily_distance_km: int | None = None
    accommodation_preference: str | None = None  # camping, hostel, hotel
    budget_per_day: float | None = None
    special_requirements: list[str] = Field(default_factory=list)


class ConversationState(BaseModel):
    """State for a conversation session."""

    conversation_id: str
    messages: list[dict[str, Any]] = Field(default_factory=list)
    trip_context: TripContext = Field(default_factory=TripContext)
    tools_called: list[str] = Field(default_factory=list)
