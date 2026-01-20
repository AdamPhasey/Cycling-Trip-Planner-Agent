import os
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Set test environment variables before importing app modules
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-for-testing")

from src.main import app
from src.agent.state import InMemoryStateStore
from src.tools.base import ToolRegistry


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def state_store():
    """Fresh state store for each test."""
    return InMemoryStateStore()


@pytest.fixture
def tool_registry():
    """Fresh tool registry for each test."""
    return ToolRegistry()


@pytest.fixture
def mock_anthropic_client():
    """Mock Anthropic client for testing without API calls."""
    with patch("src.agent.orchestrator.anthropic.Anthropic") as mock:
        mock_instance = MagicMock()
        mock.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def sample_route_input():
    """Sample input for route tool."""
    return {
        "start_location": "Berlin",
        "end_location": "Prague",
        "waypoints": ["Dresden"],
        "avoid_highways": True,
        "prefer_bike_paths": True,
    }


@pytest.fixture
def sample_accommodation_input():
    """Sample input for accommodation tool."""
    return {
        "location": "Dresden",
        "check_in_date": "2024-06-15",
        "check_out_date": "2024-06-16",
        "accommodation_type": "hostel",
        "max_price_per_night": 50,
        "bike_storage_required": True,
    }


@pytest.fixture
def sample_weather_input():
    """Sample input for weather tool."""
    return {
        "location": "Dresden",
        "start_date": "2024-06-15",
        "end_date": "2024-06-18",
    }


@pytest.fixture
def sample_elevation_input():
    """Sample input for elevation tool."""
    return {
        "start_location": "Berlin",
        "end_location": "Prague",
        "waypoints": ["Dresden"],
    }
