from abc import ABC, abstractmethod
from typing import Any, TypeVar
from pydantic import BaseModel

InputT = TypeVar("InputT", bound=BaseModel)
OutputT = TypeVar("OutputT", bound=BaseModel)


class BaseTool(ABC):
    """Base class for all tools."""

    name: str
    description: str
    input_model: type[BaseModel]
    output_model: type[BaseModel]

    @abstractmethod
    def execute(self, input_data: BaseModel) -> BaseModel:
        """Execute the tool with the given input."""
        pass

    def get_schema(self) -> dict[str, Any]:
        """Generate the JSON schema for Claude's tool definition."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_model.model_json_schema(),
        }


class ToolRegistry:
    """Registry for managing and executing tools."""

    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a tool."""
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        """Get a tool by name."""
        return self._tools.get(name)

    def execute(self, name: str, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute a tool by name with the given input data."""
        tool = self._tools.get(name)
        if not tool:
            raise ValueError(f"Unknown tool: {name}")

        validated_input = tool.input_model.model_validate(input_data)
        result = tool.execute(validated_input)
        return result.model_dump(mode="json")

    def get_all_schemas(self) -> list[dict[str, Any]]:
        """Get schemas for all registered tools."""
        return [tool.get_schema() for tool in self._tools.values()]

    def list_tools(self) -> list[str]:
        """List all registered tool names."""
        return list(self._tools.keys())


# Global registry instance
registry = ToolRegistry()
