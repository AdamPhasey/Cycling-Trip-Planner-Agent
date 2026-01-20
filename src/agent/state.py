from typing import Any
from src.models.conversation import ConversationState, TripContext


class InMemoryStateStore:
    """In-memory storage for conversation states."""

    def __init__(self):
        self._states: dict[str, ConversationState] = {}

    def get(self, conversation_id: str) -> ConversationState:
        """Get or create a conversation state."""
        if conversation_id not in self._states:
            self._states[conversation_id] = ConversationState(
                conversation_id=conversation_id
            )
        return self._states[conversation_id]

    def save(self, state: ConversationState) -> None:
        """Save a conversation state."""
        self._states[state.conversation_id] = state

    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation state. Returns True if it existed."""
        if conversation_id in self._states:
            del self._states[conversation_id]
            return True
        return False

    def exists(self, conversation_id: str) -> bool:
        """Check if a conversation exists."""
        return conversation_id in self._states

    def add_message(
        self, conversation_id: str, role: str, content: str | list[dict[str, Any]]
    ) -> None:
        """Add a message to a conversation."""
        state = self.get(conversation_id)
        state.messages.append({"role": role, "content": content})
        self.save(state)

    def get_messages(self, conversation_id: str) -> list[dict[str, Any]]:
        """Get all messages for a conversation."""
        return self.get(conversation_id).messages

    def update_trip_context(
        self, conversation_id: str, **updates: Any
    ) -> TripContext:
        """Update trip context with new values."""
        state = self.get(conversation_id)
        for key, value in updates.items():
            if hasattr(state.trip_context, key):
                setattr(state.trip_context, key, value)
        self.save(state)
        return state.trip_context

    def record_tool_call(self, conversation_id: str, tool_name: str) -> None:
        """Record that a tool was called."""
        state = self.get(conversation_id)
        state.tools_called.append(tool_name)
        self.save(state)

    def clear_all(self) -> None:
        """Clear all conversation states."""
        self._states.clear()


# Global state store instance
state_store = InMemoryStateStore()
