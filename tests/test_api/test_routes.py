import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


class TestHealthEndpoint:
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


class TestRootEndpoint:
    def test_root(self, client):
        """Test root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Cycling Trip Planner API"
        assert "docs" in data


class TestChatEndpoint:
    def test_chat_new_conversation(self):
        """Test starting a new conversation."""
        with patch("src.api.routes.orchestrator") as mock_orchestrator:
            mock_orchestrator.chat.return_value = "Hello! How can I help?"

            from src.main import app
            client = TestClient(app)

            response = client.post(
                "/api/chat",
                json={"message": "Hi there!"},
            )

            assert response.status_code == 200
            data = response.json()
            assert "response" in data
            assert "conversation_id" in data
            assert data["response"] == "Hello! How can I help?"

    def test_chat_continue_conversation(self):
        """Test continuing an existing conversation."""
        with patch("src.api.routes.orchestrator") as mock_orchestrator:
            mock_orchestrator.chat.return_value = "Sure, continuing..."

            from src.main import app
            client = TestClient(app)

            response = client.post(
                "/api/chat",
                json={
                    "message": "Tell me more",
                    "conversation_id": "existing-conv-123",
                },
            )

            assert response.status_code == 200
            data = response.json()
            assert data["conversation_id"] == "existing-conv-123"
            mock_orchestrator.chat.assert_called_with(
                "existing-conv-123", "Tell me more"
            )

    def test_chat_empty_message(self, client):
        """Test chat with empty message."""
        response = client.post(
            "/api/chat",
            json={"message": ""},
        )

        assert response.status_code == 422  # Validation error

    def test_chat_error_handling(self):
        """Test chat error handling."""
        with patch("src.api.routes.orchestrator") as mock_orchestrator:
            mock_orchestrator.chat.side_effect = Exception("API Error")

            from src.main import app
            client = TestClient(app)

            response = client.post(
                "/api/chat",
                json={"message": "Test"},
            )

            assert response.status_code == 500


class TestConversationEndpoint:
    def test_get_conversation_state(self):
        """Test getting conversation state."""
        with patch("src.api.routes.orchestrator") as mock_orchestrator:
            mock_orchestrator.get_conversation_state.return_value = {
                "conversation_id": "test-123",
                "message_count": 4,
                "trip_context": {"start_location": "Berlin"},
                "tools_called": ["get_route"],
            }

            from src.main import app
            client = TestClient(app)

            response = client.get("/api/conversation/test-123")

            assert response.status_code == 200
            data = response.json()
            assert data["conversation_id"] == "test-123"
            assert data["message_count"] == 4

    def test_delete_conversation(self):
        """Test deleting a conversation."""
        with patch("src.api.routes.orchestrator") as mock_orchestrator:
            mock_orchestrator.clear_conversation.return_value = True

            from src.main import app
            client = TestClient(app)

            response = client.delete("/api/conversation/test-123")

            assert response.status_code == 200
            mock_orchestrator.clear_conversation.assert_called_with("test-123")

    def test_delete_nonexistent_conversation(self):
        """Test deleting nonexistent conversation."""
        with patch("src.api.routes.orchestrator") as mock_orchestrator:
            mock_orchestrator.clear_conversation.return_value = False

            from src.main import app
            client = TestClient(app)

            response = client.delete("/api/conversation/nonexistent")

            assert response.status_code == 404
