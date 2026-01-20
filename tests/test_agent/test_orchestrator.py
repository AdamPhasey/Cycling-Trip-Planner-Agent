import pytest
from unittest.mock import MagicMock, patch
from src.agent.orchestrator import TripPlannerOrchestrator


class TestTripPlannerOrchestrator:
    @pytest.fixture
    def orchestrator_with_mock(self):
        """Create orchestrator with mocked Anthropic client."""
        mock_settings = MagicMock()
        mock_settings.anthropic_api_key = "test-key"
        mock_settings.claude_model = "claude-sonnet-4-20250514"

        with patch("src.agent.orchestrator.get_settings", return_value=mock_settings):
            with patch("src.agent.orchestrator.anthropic.Anthropic") as mock_anthropic:
                mock_client = MagicMock()
                mock_anthropic.return_value = mock_client
                orchestrator = TripPlannerOrchestrator()
                yield orchestrator, mock_client

    def test_chat_simple_response(self, orchestrator_with_mock):
        """Test simple chat response without tool calls."""
        orchestrator, mock_client = orchestrator_with_mock

        # Mock response with just text
        mock_response = MagicMock()
        mock_response.stop_reason = "end_turn"
        mock_text_block = MagicMock()
        mock_text_block.text = "Hello! How can I help plan your cycling trip?"
        mock_text_block.type = "text"
        mock_response.content = [mock_text_block]
        mock_client.messages.create.return_value = mock_response

        result = orchestrator.chat("test-conv", "Hi!")

        assert "Hello" in result
        mock_client.messages.create.assert_called_once()

    def test_chat_with_tool_use(self, orchestrator_with_mock):
        """Test chat that involves tool calls."""
        orchestrator, mock_client = orchestrator_with_mock

        # First response: tool use
        tool_use_response = MagicMock()
        tool_use_response.stop_reason = "tool_use"
        tool_block = MagicMock()
        tool_block.type = "tool_use"
        tool_block.name = "get_route"
        tool_block.id = "tool_123"
        tool_block.input = {
            "start_location": "Berlin",
            "end_location": "Prague",
        }
        tool_use_response.content = [tool_block]

        # Second response: final text
        final_response = MagicMock()
        final_response.stop_reason = "end_turn"
        text_block = MagicMock()
        text_block.text = "I found a great route for you!"
        text_block.type = "text"
        final_response.content = [text_block]

        mock_client.messages.create.side_effect = [
            tool_use_response,
            final_response,
        ]

        result = orchestrator.chat("test-conv-2", "Plan a trip from Berlin to Prague")

        assert "route" in result.lower()
        assert mock_client.messages.create.call_count == 2

    def test_max_iterations_limit(self, orchestrator_with_mock):
        """Test that max iterations prevents infinite loops."""
        orchestrator, mock_client = orchestrator_with_mock
        orchestrator.max_iterations = 3

        # Always return tool use (simulate infinite loop)
        tool_use_response = MagicMock()
        tool_use_response.stop_reason = "tool_use"
        tool_block = MagicMock()
        tool_block.type = "tool_use"
        tool_block.name = "get_route"
        tool_block.id = "tool_123"
        tool_block.input = {
            "start_location": "A",
            "end_location": "B",
        }
        tool_use_response.content = [tool_block]
        mock_client.messages.create.return_value = tool_use_response

        result = orchestrator.chat("test-conv-3", "Test")

        assert "trouble processing" in result.lower()
        assert mock_client.messages.create.call_count == 3

    def test_get_conversation_state(self, orchestrator_with_mock):
        """Test getting conversation state."""
        orchestrator, mock_client = orchestrator_with_mock

        # Create a conversation first
        mock_response = MagicMock()
        mock_response.stop_reason = "end_turn"
        mock_text_block = MagicMock()
        mock_text_block.text = "Hello!"
        mock_text_block.type = "text"
        mock_response.content = [mock_text_block]
        mock_client.messages.create.return_value = mock_response

        orchestrator.chat("test-conv-4", "Hi")
        state = orchestrator.get_conversation_state("test-conv-4")

        assert state["conversation_id"] == "test-conv-4"
        assert state["message_count"] == 2  # user + assistant
        assert "trip_context" in state
        assert "tools_called" in state

    def test_clear_conversation(self, orchestrator_with_mock):
        """Test clearing a conversation."""
        orchestrator, mock_client = orchestrator_with_mock

        # Create conversation
        mock_response = MagicMock()
        mock_response.stop_reason = "end_turn"
        mock_text_block = MagicMock()
        mock_text_block.text = "Hello!"
        mock_text_block.type = "text"
        mock_response.content = [mock_text_block]
        mock_client.messages.create.return_value = mock_response

        orchestrator.chat("test-conv-5", "Hi")
        assert orchestrator.clear_conversation("test-conv-5") is True
        assert orchestrator.clear_conversation("test-conv-5") is False
