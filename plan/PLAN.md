# Cycling Trip Planner Agent - Implementation Plan

## Summary

Build a conversational AI agent using FastAPI + Claude that helps cyclists plan multi-day bike trips. The agent will gather requirements, call tools for route/accommodation/weather/elevation data, and present day-by-day itineraries.

## Project Structure

```
/src
  /agent
    __init__.py
    orchestrator.py    # Agentic loop for Claude tool-use
    prompts.py         # System prompt for trip planning
    state.py           # Conversation state management
  /tools
    __init__.py
    base.py            # BaseTool interface and registry
    route.py           # get_route (mock)
    accommodation.py   # find_accommodation (mock)
    weather.py         # get_weather (mock)
    elevation.py       # get_elevation_profile (mock)
  /api
    __init__.py
    routes.py          # POST /chat endpoint
    schemas.py         # Pydantic request/response models
  /models
    __init__.py
    conversation.py    # Message and state models
    tools.py           # Tool input/output models
  config.py            # Settings from environment
  main.py              # FastAPI app entry
/tests
  test_tools/          # Tool unit tests
  test_agent/          # Orchestrator tests
  test_api/            # API endpoint tests
README.md
pyproject.toml
.env.example
```

## Implementation Steps

### Phase 1: Project Setup

1. Create `pyproject.toml` with dependencies (fastapi, anthropic, pydantic, pytest)
2. Create `.env.example` with `ANTHROPIC_API_KEY` placeholder
3. Create `src/config.py` for settings management

### Phase 2: Core Models

4. Create `src/models/conversation.py` - Message, ConversationState, TripContext
5. Create `src/models/tools.py` - All tool input/output Pydantic models

### Phase 3: Tool System

6. Create `src/tools/base.py` - BaseTool abstract class and ToolRegistry
7. Create `src/tools/route.py` - GetRouteTool with mock waypoints data
8. Create `src/tools/accommodation.py` - FindAccommodationTool with mock listings
9. Create `src/tools/weather.py` - GetWeatherTool with mock forecasts
10. Create `src/tools/elevation.py` - GetElevationProfileTool with mock terrain data
11. Create `src/tools/poi.py` - GetPointsOfInterestTool (bonus)
12. Create `src/tools/visa.py` - CheckVisaRequirementsTool (bonus)
13. Create `src/tools/budget.py` - EstimateBudgetTool (bonus)

### Phase 4: Agent Orchestration

14. Create `src/agent/state.py` - InMemoryStateStore for conversation persistence
15. Create `src/agent/prompts.py` - System prompt guiding multi-step trip planning
16. Create `src/agent/orchestrator.py` - Agentic loop that:
    - Sends messages to Claude with tool definitions
    - Executes tool calls and adds results
    - Loops until Claude returns final text response

### Phase 5: API Layer

17. Create `src/api/schemas.py` - ChatRequest, ChatResponse models
18. Create `src/api/routes.py` - POST /chat and GET /health endpoints
19. Create `src/main.py` - FastAPI app with routes and error handlers

### Phase 6: Testing

20. Write tool tests (test mock data returns, schema generation)
21. Write orchestrator tests (conversation flow, tool execution)
22. Write API tests (endpoint responses, error handling)

### Phase 7: Documentation

23. Write `README.md` with setup instructions, architecture decisions, future improvements

## Key Architecture Decisions

### Tool-Use Pattern

- Each tool is a class with Pydantic input/output models
- Tools auto-generate JSON schema for Claude API
- ToolRegistry manages all tools and executes by name

### Agentic Loop

```python
while not done:
    response = claude.messages.create(messages, tools)
    if response has tool_use:
        execute tools, add results to messages
    else:
        return final text response
```

### Conversation State

- In-memory store keyed by `conversation_id`
- Messages stored in Claude API format
- State includes extracted trip context (locations, dates, preferences)

### System Prompt Strategy

- Instructs Claude to gather essential info before calling tools
- Defines systematic planning: route → elevation → weather → accommodation
- Guides output structure: day-by-day itinerary with all details

## Files to Modify/Create

All files are new (empty repository):

- `pyproject.toml`
- `src/config.py`
- `src/main.py`
- `src/models/conversation.py`
- `src/models/tools.py`
- `src/tools/base.py`
- `src/tools/route.py`
- `src/tools/accommodation.py`
- `src/tools/weather.py`
- `src/tools/elevation.py`
- `src/agent/state.py`
- `src/agent/prompts.py`
- `src/agent/orchestrator.py`
- `src/api/schemas.py`
- `src/api/routes.py`
- `tests/conftest.py`
- `src/tools/poi.py`
- `src/tools/visa.py`
- `src/tools/budget.py`
- `tests/test_tools/*.py`
- `README.md`
- `.env.example`

## Verification

1. Run `pytest` to verify all tests pass
2. Start server with `uvicorn src.main:app`
3. Test conversation flow:
   - Send initial trip request
   - Verify agent asks clarifying questions
   - Verify tools are called in logical sequence
   - Verify day-by-day itinerary is returned
4. Test conversation continuation with `conversation_id`