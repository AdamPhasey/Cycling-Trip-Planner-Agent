import json
from typing import Any
import anthropic
from src.config import get_settings
from src.tools import registry
from src.agent.state import state_store
from src.agent.prompts import SYSTEM_PROMPT


class TripPlannerOrchestrator:
    """Orchestrates the agentic loop for trip planning conversations."""

    def __init__(self):
        settings = get_settings()
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.claude_model
        self.max_iterations = 10  # Prevent infinite loops

    def chat(self, conversation_id: str, user_message: str) -> str:
        """
        Process a user message and return the assistant's response.

        This implements the agentic loop:
        1. Send messages to Claude with tool definitions
        2. If Claude requests tool calls, execute them and add results
        3. Continue until Claude returns a final text response
        """
        # Add user message to state
        state_store.add_message(conversation_id, "user", user_message)

        # Get conversation history
        messages = state_store.get_messages(conversation_id)

        # Get tool schemas
        tools = registry.get_all_schemas()

        iterations = 0
        while iterations < self.max_iterations:
            iterations += 1

            # Call Claude
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=tools,
                messages=messages,
            )

            # Check stop reason
            if response.stop_reason == "end_turn":
                # Claude finished with a text response
                assistant_content = self._extract_text_content(response.content)
                state_store.add_message(
                    conversation_id, "assistant", assistant_content
                )
                return assistant_content

            elif response.stop_reason == "tool_use":
                # Claude wants to use tools
                tool_results = self._process_tool_calls(
                    conversation_id, response.content
                )

                # Add assistant message with tool calls
                messages.append({
                    "role": "assistant",
                    "content": response.content,
                })

                # Add tool results
                messages.append({
                    "role": "user",
                    "content": tool_results,
                })

            else:
                # Unexpected stop reason
                break

        # If we hit max iterations, return what we have
        return "I apologize, but I'm having trouble processing your request. Please try rephrasing or simplifying your question."

    def _process_tool_calls(
        self, conversation_id: str, content: list[Any]
    ) -> list[dict[str, Any]]:
        """Process tool calls from Claude's response."""
        tool_results = []

        for block in content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input
                tool_use_id = block.id

                # Record the tool call
                state_store.record_tool_call(conversation_id, tool_name)

                try:
                    # Execute the tool
                    result = registry.execute(tool_name, tool_input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": json.dumps(result),
                    })
                except Exception as e:
                    # Return error to Claude
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": json.dumps({"error": str(e)}),
                        "is_error": True,
                    })

        return tool_results

    def _extract_text_content(self, content: list[Any]) -> str:
        """Extract text content from Claude's response."""
        text_parts = []
        for block in content:
            if hasattr(block, "text"):
                text_parts.append(block.text)
        return "\n".join(text_parts)

    def get_conversation_state(self, conversation_id: str) -> dict[str, Any]:
        """Get the current state of a conversation."""
        state = state_store.get(conversation_id)
        return {
            "conversation_id": state.conversation_id,
            "message_count": len(state.messages),
            "trip_context": state.trip_context.model_dump(),
            "tools_called": state.tools_called,
        }

    def clear_conversation(self, conversation_id: str) -> bool:
        """Clear a conversation's state."""
        return state_store.delete(conversation_id)


# Lazy-loaded global orchestrator instance
_orchestrator: TripPlannerOrchestrator | None = None


def get_orchestrator() -> TripPlannerOrchestrator:
    """Get or create the global orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = TripPlannerOrchestrator()
    return _orchestrator


class OrchestratorProxy:
    """Proxy that lazily initializes the orchestrator on first use."""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_orchestrator(), name)


orchestrator = OrchestratorProxy()
