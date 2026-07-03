# Property Discovery Agent

A conversational AI agent that helps home buyers find, analyze, and shortlist properties in Bengaluru by autonomously choosing tools, combining mock listings with neighbourhood data, and ranking candidates against stated priorities.

# Live Demo Link: https://propertydiscoveryagent.streamlit.app/

## Status

| Stage | Status |
|-------|--------|
| Scaffold + seed data | Done |
| Tools | Done |
| LangGraph agent | Done |
| FastAPI `/chat` | Done |
| Streamlit frontend | Done |

## Quick start

```bash
# 1. Clone and enter the repo
cd property-discovery-agent

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env          # Windows
# cp .env.example .env        # macOS/Linux
# Edit .env and set GROQ_API_KEY (free tier at https://console.groq.com)

# 5. Run API
set PYTHONPATH=src
uvicorn property_agent.main:app --reload --port 8000

# Tool calls are logged to the console (evidence of autonomous tool selection):
#   TOOL CALL → search_properties | args={...}
#   TOOL RESULT ← search_properties | summary=[...]

# 6. Run Streamlit UI (in a second terminal)
streamlit run frontend/streamlit_app.py
```

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Groq API key (OpenAI-compatible; free tier, no card required) |
| `GROQ_MODEL` | No | Model ID (default: `llama-3.3-70b-versatile`) |
| `GROQ_BASE_URL` | No | Groq OpenAI-compatible base URL (default: `https://api.groq.com/openai/v1`) |
| `FASTAPI_HOST` | No | API bind host (default: `0.0.0.0`) |
| `FASTAPI_PORT` | No | API port (default: `8000`) |
| `STREAMLIT_API_URL` | No | Backend URL for Streamlit (default: `http://localhost:8000`) |
| `LOG_LEVEL` | No | Logging level (default: `INFO`) |

## Architecture

```mermaid
flowchart LR
    User([Buyer]) --> UI[Streamlit Chat UI]
    UI -->|POST /chat| API[FastAPI Backend]
    API --> Session[(In-Memory Session Store)]
    API --> Agent[LangGraph Agent]
    Agent -->|tool use| LLM[Groq Llama 3.3 70B via OpenAI client]
    LLM --> Agent
    Agent --> Tools{Agent Tools}
    Tools --> Search[search_properties]
    Tools --> Neighbourhood[get_neighbourhood_info]
    Tools --> Commute[get_commute_time]
    Tools --> Rank[rank_properties]
    Tools --> PriceHist[get_price_history]
    Search --> Data[(Mock JSON Datasets)]
    Neighbourhood --> Data
    Commute --> Mock[Mock Commute Formula]
    Rank --> Data
    PriceHist --> Data
    Agent -->|ranked shortlist + justification| API
    API --> UI
```

## What's live vs. mocked

| Component | Status |
|-----------|--------|
| Property listings | **Mocked** — `data/properties.json` (~50 Bengaluru listings) |
| Neighbourhood info | **Mocked** — `data/neighbourhoods.json` |
| Commute times | **Mocked** — deterministic formula (no live routing API) |
| Price history | **Mocked** — `data/price_history.json` |
| LLM reasoning & tool selection | **Live** — Groq (`llama-3.3-70b-versatile`) via LangGraph ReAct loop |

## Project structure

```
property-discovery-agent/
├── data/                   # Mock seed datasets (committed)
├── src/property_agent/     # Core package (models, tools, agent, API)
├── frontend/               # Streamlit chat UI
├── scripts/                # Seed data generator
└── tests/
```

## Regenerating seed data

```bash
python scripts/generate_seed_data.py
# or, if Python is unavailable:
node scripts/generate_seed_data.js
```

## Deployment

- **API:** `Procfile` / `render.yaml` configured for Render/Railway/Fly.io
- Set `PYTHONPATH=src` and provide `GROQ_API_KEY` in the host environment

## Documentation

- `WRITEUP.md` — approach, ranking, trade-offs (added in final stage)
