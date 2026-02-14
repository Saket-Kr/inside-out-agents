# Inside Out Agents

A multi-agent system that simulates the internal emotional dialogue humans experience when processing events and experiences. Directly inspired by *Inside Out* — each emotion is an autonomous agent with its own personality, and they converse with each other in real-time to explore a situation from every emotional angle.

The system uses an LLM-powered orchestrator to drive a natural back-and-forth between emotions: Anger might push back on Sadness, Optimism might reframe what Guilt just said, and Curiosity might ask the question no one else thought of.

## How It Works

```
User describes a situation
        │
        ▼
┌─────────────────┐
│  Gatherer Agent  │  Asks 2-4 clarifying questions to understand context
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Orchestrator    │  Selects relevant emotions, sequences the conversation
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  Emotional Dialogue (4-6 emotions, ~10 turns)│
│                                              │
│  Sadness:  "This really hurts..."            │
│  Anger:    "Hurt? We should be furious!"     │
│  Guilt:    "Maybe it was our fault..."       │
│  Anger:    "Don't you dare blame us!"        │
│  Optimism: "At least now we know."           │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│  Summarizer      │  Synthesizes a reflective overview
└─────────────────┘
```

Emotions don't give independent statements — they have a real conversation, directly referencing and reacting to what the others said.

## Architecture

**Backend** — Python, FastAPI, async throughout. SSE streaming delivers tokens to the frontend in real-time.

**Frontend** — Plain HTML/JS/CSS. No build step. Single scrollable page with live-streaming emotion bubbles and a pulsing indicator for the active speaker.

**LLM** — Any OpenAI-compatible API (self-hosted or cloud). The system is designed for reasoning models that use `reasoning_content` tokens alongside `content`, but works with standard models too.

### Agent Design

All agents extend a common `BaseAgent` and share a single async LLM client.

| Agent | Role |
|---|---|
| **GathererAgent** | Empathetic interviewer — gathers situational context through follow-up questions |
| **OrchestratorAgent** | Selects which emotions participate, decides who speaks next based on conversational dynamics |
| **EmotionalAgents** (13) | Each embodies a single emotion with distinct voice traits and temperature settings |
| **SummarizerAgent** | Produces a brief second-person reflection synthesizing all perspectives |

Emotional agents self-register with a factory at import time. Adding a new emotion is three steps: config entry, agent file, import line.

### Emotions

Anger, Happiness, Sadness, Anxiety, Embarrassment, Gratitude, Nostalgia, Optimism, Pessimism, Curiosity, Jealousy, Pride, Guilt

Each has a tuned temperature (0.6–0.8), a unique voice profile, and a frontend color.

## Getting Started

### Prerequisites

- Python 3.10+
- Access to an OpenAI-compatible LLM endpoint

### Setup

```bash
git clone https://github.com/<your-username>/inside-out-agents.git
cd inside-out-agents

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```env
LLM_BASE_URL=http://localhost:8000/v1
LLM_API_KEY=your-api-key
LLM_MODEL=your-model-name
HOST=0.0.0.0
PORT=8080
```

### Run

```bash
python -m backend.main
```

Open [http://localhost:8080](http://localhost:8080).

## Project Structure

```
inside-out-agents/
├── backend/
│   ├── agents/
│   │   ├── base_agent.py              # Abstract base — respond(), respond_stream()
│   │   ├── gatherer_agent.py           # Context-gathering Q&A
│   │   ├── orchestrator_agent.py       # LLM-powered turn sequencing
│   │   ├── summarizer_agent.py         # Post-dialogue reflection
│   │   └── emotional/                  # 13 emotion agents + factory
│   ├── services/
│   │   ├── llm_client.py              # Async LLM client (streaming + non-streaming)
│   │   └── conversation_service.py     # Central orchestration, SSE event generation
│   ├── session/
│   │   └── manager.py                 # In-memory session state
│   ├── routes/                        # FastAPI endpoints
│   ├── core/                          # Config, logging, Pydantic models
│   ├── app.py                         # App factory
│   └── main.py                        # Entry point
├── frontend/
│   ├── index.html
│   ├── css/styles.css
│   └── js/                            # app.js, sse.js, ui.js, emotions.js
├── requirements.txt
└── .env
```

## Technical Decisions

- **SSE-over-POST** instead of WebSockets or EventSource — simpler than WebSockets, and `EventSource` only supports GET. Each user action returns a streaming response via `fetch()`.
- **Raw httpx for streaming** — the OpenAI Python SDK doesn't expose `reasoning_content` tokens from reasoning models. The streaming client parses SSE chunks directly to handle both standard and reasoning model output.
- **LLM-powered orchestration** — the orchestrator uses an LLM call each turn (not round-robin or rules) to pick who speaks next based on conversational dynamics. Fallback to least-spoken emotion if the LLM call fails.
- **Self-registering agents** — each emotion agent registers itself with a factory at import time, keeping the pattern extensible without a central registry.

## License

MIT
