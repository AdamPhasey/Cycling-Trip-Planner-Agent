import pytest
from src.agent.state import InMemoryStateStore
from src.models.conversation import ConversationState


class TestInMemoryStateStore:
    def test_get_creates_new_state(self, state_store):
        """Test that get creates a new state if it doesn't exist."""
        state = state_store.get("test-conv-1")

        assert isinstance(state, ConversationState)
        assert state.conversation_id == "test-conv-1"
        assert state.messages == []
        assert state.tools_called == []

    def test_get_returns_existing_state(self, state_store):
        """Test that get returns existing state."""
        state1 = state_store.get("test-conv-1")
        state1.messages.append({"role": "user", "content": "Hello"})
        state_store.save(state1)

        state2 = state_store.get("test-conv-1")
        assert len(state2.messages) == 1

    def test_save_and_retrieve(self, state_store):
        """Test saving and retrieving state."""
        state = ConversationState(conversation_id="test-conv-2")
        state.messages.append({"role": "user", "content": "Test message"})
        state_store.save(state)

        retrieved = state_store.get("test-conv-2")
        assert retrieved.messages == state.messages

    def test_delete_existing(self, state_store):
        """Test deleting existing conversation."""
        state_store.get("test-conv-1")
        result = state_store.delete("test-conv-1")

        assert result is True
        assert not state_store.exists("test-conv-1")

    def test_delete_nonexistent(self, state_store):
        """Test deleting nonexistent conversation."""
        result = state_store.delete("nonexistent")
        assert result is False

    def test_exists(self, state_store):
        """Test exists check."""
        assert not state_store.exists("test-conv-1")

        state_store.get("test-conv-1")
        assert state_store.exists("test-conv-1")

    def test_add_message(self, state_store):
        """Test adding messages."""
        state_store.add_message("conv-1", "user", "Hello")
        state_store.add_message("conv-1", "assistant", "Hi there!")

        messages = state_store.get_messages("conv-1")
        assert len(messages) == 2
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == "Hello"
        assert messages[1]["role"] == "assistant"

    def test_update_trip_context(self, state_store):
        """Test updating trip context."""
        context = state_store.update_trip_context(
            "conv-1",
            start_location="Berlin",
            end_location="Prague",
            num_days=5,
        )

        assert context.start_location == "Berlin"
        assert context.end_location == "Prague"
        assert context.num_days == 5

        # Verify persistence
        state = state_store.get("conv-1")
        assert state.trip_context.start_location == "Berlin"

    def test_record_tool_call(self, state_store):
        """Test recording tool calls."""
        state_store.record_tool_call("conv-1", "get_route")
        state_store.record_tool_call("conv-1", "get_weather")

        state = state_store.get("conv-1")
        assert state.tools_called == ["get_route", "get_weather"]

    def test_clear_all(self, state_store):
        """Test clearing all states."""
        state_store.get("conv-1")
        state_store.get("conv-2")
        state_store.get("conv-3")

        state_store.clear_all()

        assert not state_store.exists("conv-1")
        assert not state_store.exists("conv-2")
        assert not state_store.exists("conv-3")
