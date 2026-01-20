# Cycling Trip Planner Agent

An AI chatbot that helps plan multi-day cycling trips using Claude.

## How to Run Locally

### 1. Setup

```bash
# Create virtual environment and install dependencies
/opt/homebrew/bin/python3.12 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

### 2. Configure API Key

```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=your-key-here
```

### 3. Run the Server

```bash
source venv/bin/activate
uvicorn src.main:app --reload
```

Server runs at http://localhost:8000

### 4. Chat with the Agent

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Plan a 5-day cycling trip from Berlin to Prague"}'
```

To continue a conversation, include the `conversation_id` from the response:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"I prefer hostels", "conversation_id":"abc-123"}'
```

### 5. Run Tests

```bash
source venv/bin/activate
pytest
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Send a message |
| `/api/conversation/{id}` | GET | Get conversation state |
| `/api/health` | GET | Health check |
| `/docs` | GET | Interactive API docs |

---

## Architecture Decisions

### Agentic Loop Pattern

The orchestrator implements a tool-use loop rather than a single API call:

```
User message → Claude (with tools) → Tool calls?
                    ↓ yes                ↓ no
            Execute tools → Add results → Loop back to Claude
                                              ↓
                                      Return final response
```

**Why**: Claude can autonomously decide which tools to call and in what order. A single trip planning request triggers 5-10+ tool calls (route → elevation → weather → accommodation → POI → budget) without hardcoding the sequence.

### Tool Registry Pattern

Tools are self-describing classes with Pydantic models:

```python
class GetRouteTool(BaseTool):
    name = "get_route"
    description = "Get a cycling route..."
    input_model = RouteInput   # Pydantic model
    output_model = RouteOutput
```

**Why**:
- JSON schemas auto-generated for Claude's tool definitions
- Input validation handled automatically
- Easy to add new tools without changing orchestrator code

### Lazy Initialization

The orchestrator uses lazy loading to avoid requiring API keys at import time:

```python
orchestrator = OrchestratorProxy()  # No API call yet
orchestrator.chat(...)              # Initialized on first use
```

**Why**: Enables testing without valid API keys and faster module imports.

### In-Memory State Store

Conversation state stored in a simple dictionary keyed by `conversation_id`.

**Why**: Simplicity for MVP. No database setup required. Trade-off: state lost on server restart.

### System Prompt Strategy

The prompt instructs Claude to:
1. Gather requirements before calling tools (dates, fitness level, preferences)
2. Follow a logical planning sequence (route → elevation → weather → accommodation)
3. Output structured day-by-day itineraries

**Why**: Produces consistent, high-quality trip plans without complex orchestration logic.

---

## Future Development

Given more time, I would prioritize:

### 1. Real API Integrations
- **Routing**: OpenRouteService or GraphHopper for actual bike-friendly routes
- **Weather**: OpenWeatherMap for real forecasts
- **Accommodation**: Booking.com or Hostelworld APIs
- **Elevation**: OpenTopoData for accurate terrain profiles

### 2. Persistent Storage
- PostgreSQL for conversation history and user accounts
- Redis for caching tool results (weather/routes don't change hourly)

### 3. Streaming Responses
- Server-Sent Events (SSE) to stream Claude's response as it generates
- Better UX for long itineraries instead of waiting for complete response

### 4. Export Functionality
- Generate PDF itineraries with maps
- Export GPX files for bike computers
- Calendar integration (ICS files)

### 5. Multi-Modal Support
- Accept photos of paper maps or route screenshots
- Generate route preview images

### 6. Enhanced Planning Features
- Multi-day route optimization (balance daily distances)
- Alternative routes for bad weather days
- Group trip coordination (multiple cyclists, different fitness levels)
- Equipment checklists based on trip duration and conditions

### 7. Production Hardening
- Rate limiting and authentication
- Request validation and sanitization
- Structured logging and monitoring
- Horizontal scaling with external state store
