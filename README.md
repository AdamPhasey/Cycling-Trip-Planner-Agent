# Cycling Trip Planner Agent

An AI chatbot that helps plan multi-day cycling trips using Claude.

## Quick Start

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

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Send a message |
| `/api/health` | GET | Health check |
| `/docs` | GET | Interactive API docs |

## Run Tests

```bash
source venv/bin/activate
pytest
```
