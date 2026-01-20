import pytest
from src.tools.base import BaseTool, ToolRegistry
from src.tools import registry
from pydantic import BaseModel


class MockInput(BaseModel):
    value: str


class MockOutput(BaseModel):
    result: str


class MockTool(BaseTool):
    name = "mock_tool"
    description = "A mock tool for testing"
    input_model = MockInput
    output_model = MockOutput

    def execute(self, input_data: MockInput) -> MockOutput:
        return MockOutput(result=f"Processed: {input_data.value}")


class TestToolRegistry:
    def test_register_and_get_tool(self, tool_registry):
        """Test registering and retrieving a tool."""
        tool = MockTool()
        tool_registry.register(tool)

        retrieved = tool_registry.get("mock_tool")
        assert retrieved is tool

    def test_get_nonexistent_tool(self, tool_registry):
        """Test getting a tool that doesn't exist."""
        result = tool_registry.get("nonexistent")
        assert result is None

    def test_execute_tool(self, tool_registry):
        """Test executing a tool by name."""
        tool = MockTool()
        tool_registry.register(tool)

        result = tool_registry.execute("mock_tool", {"value": "test"})
        assert result == {"result": "Processed: test"}

    def test_execute_unknown_tool(self, tool_registry):
        """Test executing an unknown tool raises error."""
        with pytest.raises(ValueError, match="Unknown tool"):
            tool_registry.execute("unknown", {})

    def test_get_all_schemas(self, tool_registry):
        """Test getting schemas for all tools."""
        tool = MockTool()
        tool_registry.register(tool)

        schemas = tool_registry.get_all_schemas()
        assert len(schemas) == 1
        assert schemas[0]["name"] == "mock_tool"

    def test_list_tools(self, tool_registry):
        """Test listing all tool names."""
        tool = MockTool()
        tool_registry.register(tool)

        tools = tool_registry.list_tools()
        assert "mock_tool" in tools


class TestGlobalRegistry:
    def test_global_registry_has_tools(self):
        """Test that global registry has all expected tools."""
        expected_tools = [
            "get_route",
            "find_accommodation",
            "get_weather",
            "get_elevation_profile",
            "get_points_of_interest",
            "check_visa_requirements",
            "estimate_budget",
        ]
        registered_tools = registry.list_tools()

        for tool in expected_tools:
            assert tool in registered_tools

    def test_global_registry_schemas_valid(self):
        """Test that all tool schemas are valid."""
        schemas = registry.get_all_schemas()

        for schema in schemas:
            assert "name" in schema
            assert "description" in schema
            assert "input_schema" in schema
            assert "properties" in schema["input_schema"]
