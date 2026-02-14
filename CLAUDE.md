# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Emo-Agent is a multi-agent emotional dialogue simulator. A user describes a situation, and the system creates an "Inside Out"-style internal debate between emotional personas (Anger, Sadness, Curiosity, etc.). An LLM-powered orchestrator picks which emotion speaks next, ensuring balanced and contextually-driven dialogue where emotions react to each other.

**Stack**: Python/FastAPI backend, plain HTML/JS/CSS frontend, SSE streaming, OpenAI-compatible client (self-hosted GPT-OSS).

## Core Behavioral Requirements

**Emotions must converse WITH each other, not give independent statements.** This is the most important design principle. Each emotion should:
- Directly reference what another emotion just said ("Anger, calm down...", "That's easy for Optimism to say, but...")
- Argue, agree, interrupt, push back — like real people in a heated group conversation
- React to the *conversation*, not just the original situation in isolation
- Keep responses short (2-3 sentences) for a fast-paced back-and-forth feel

The orchestrator picks who speaks next based on who would most naturally want to REACT to what was just said — not round-robin.

**UI must keep all content visible.** The page is a single scrollable flow — gathering Q&A, then the emotional dialogue below it, then the summary. Nothing disappears. "Start New" button lives in the header top-right.

## Commands

```bash
pip install -r requirements.txt                  # Install dependencies
python -m backend.main                            # Run server (default: http://localhost:8080)
uvicorn backend.main:app --host 0.0.0.0 --port 8080 --reload  # Alternative with reload
```

Configure `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, `HOST`, `PORT` in `.env`.

No test suite yet (`tests/` directory exists but is empty).

## Architecture

### Conversation Flow (3 phases)

**Gathering** → **Emotional Dialogue** → **Summary**

1. `GathererAgent` asks 2-4 context questions, signals completion via `[GATHERING_COMPLETE]` marker
2. `OrchestratorAgent` selects 4-6 relevant emotions, then turn-by-turn picks who speaks next (up to 10 turns). Each emotion receives the full dialogue transcript for inter-agent reactions.
3. `SummarizerAgent` produces a reflective synthesis

### Agent Hierarchy

```
BaseAgent (ABC) — backend/agents/base_agent.py
├── GathererAgent — backend/agents/gatherer_agent.py
├── OrchestratorAgent — backend/agents/orchestrator_agent.py (JSON output, low temp 0.4)
├── SummarizerAgent — backend/agents/summarizer_agent.py
└── BaseEmotionalAgent — backend/agents/emotional/base_emotional_agent.py
    └── 13 emotion agents (each self-registers with EmotionalAgentFactory)
```

All agents share a single `LLMClient` (`openai.AsyncOpenAI`) instance. The model is configurable via `LLM_MODEL` env var. The client handles `None` content responses (some models return content in a `reasoning` field).

### Self-Registration Pattern

Each emotion agent file calls `EmotionalAgentFactory.register("key", AgentClass)` at import time. `backend/app.py` imports all emotion modules to trigger registration.

**To add a new emotion:**
1. Add config to `EMOTIONAL_AGENTS` dict in `backend/core/config.py`
2. Create agent file in `backend/agents/emotional/` (extend `BaseEmotionalAgent`, register)
3. Add import in `backend/app.py`

### SSE Streaming

Backend uses SSE-over-POST (not EventSource, since we need POST bodies). Key events: `session_created`, `phase_change`, `gatherer_message`, `emotions_selected`, `emotion_start`, `token`, `emotion_end`, `summary_start`, `summary_end`, `conversation_end`.

The `ConversationService` (`backend/services/conversation_service.py`) is the central orchestration layer that wires all agents and yields SSE events.

### Frontend

Single-page HTML served at `/`. Static files at `/static/`. Single scrollable flow — all sections (gathering, dialogue, summary) remain visible. Emotion chips with pulsing animation for active speaker. Dark theme with per-emotion colors. "Start New" button in header top-right.

### Key Files

- `backend/core/config.py` — all emotion configs (name, description, temperature, color, voice_traits), env vars, conversation limits
- `backend/services/conversation_service.py` — central orchestration, yields SSE events
- `backend/agents/orchestrator_agent.py` — LLM-powered emotion selection and turn sequencing with JSON parsing + fallback
- `backend/agents/emotional/base_emotional_agent.py` — system prompt and respond_to_situation() that drive the conversational behavior
- `backend/services/llm_client.py` — async OpenAI client with `chat()` and `chat_stream()`

### 13 Emotions

Anger, Happiness, Sadness, Anxiety, Embarrassment, Gratitude, Nostalgia, Optimism, Pessimism, Curiosity, Jealousy, Pride, Guilt

### Legacy Code

The `src/` directory contains the original CLI-based version (no longer used). The active codebase is in `backend/` and `frontend/`.
