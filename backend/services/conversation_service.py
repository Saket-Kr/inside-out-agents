import json
from typing import AsyncGenerator

from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory
from backend.agents.gatherer_agent import GathererAgent
from backend.agents.orchestrator_agent import OrchestratorAgent
from backend.agents.summarizer_agent import SummarizerAgent
from backend.core.config import (
    EMOTIONAL_AGENTS,
    MAX_EMOTION_TURNS,
    MAX_GATHERING_TURNS,
    MIN_GATHERING_TURNS,
)
from backend.core.logger import logger
from backend.services.llm_client import LLMClient
from backend.session.manager import ConversationPhase, Session, SessionManager


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


class ConversationService:
    def __init__(self, llm_client: LLMClient, session_manager: SessionManager):
        self.llm = llm_client
        self.sessions = session_manager
        self._gatherers: dict[str, GathererAgent] = {}
        self._orchestrators: dict[str, OrchestratorAgent] = {}
        self._emotion_agents: dict[str, dict[str, BaseEmotionalAgent]] = {}

    async def handle_user_message(
        self, session_id: str, user_message: str
    ) -> AsyncGenerator[str, None]:
        session = self.sessions.get_session(session_id)
        if not session:
            yield _sse("error", {"message": "Session not found"})
            return

        if session.phase == ConversationPhase.GATHERING:
            async for event in self._handle_gathering(session, user_message):
                yield event

    async def _handle_gathering(
        self, session: Session, user_message: str
    ) -> AsyncGenerator[str, None]:
        if session.session_id not in self._gatherers:
            self._gatherers[session.session_id] = GathererAgent(self.llm)

        gatherer = self._gatherers[session.session_id]
        session.gathering_turn_count += 1

        force_complete = session.gathering_turn_count >= MAX_GATHERING_TURNS
        allow_complete = session.gathering_turn_count >= MIN_GATHERING_TURNS

        try:
            question, is_complete = await gatherer.ask_question(user_message)
        except Exception as e:
            logger.error(f"Gatherer error: {type(e).__name__}: {e}", exc_info=True)
            yield _sse("error", {"message": f"Failed to process your response: {e}"})
            return

        if force_complete or (allow_complete and is_complete):
            session.gathered_context = gatherer.get_gathered_context()
            session.phase = ConversationPhase.DIALOGUE
            yield _sse("gatherer_message", {"text": question})
            yield _sse("phase_change", {"phase": "dialogue"})
            async for event in self._run_dialogue(session):
                yield event
        else:
            yield _sse("gatherer_message", {"text": question})

    async def _run_dialogue(
        self, session: Session
    ) -> AsyncGenerator[str, None]:
        orchestrator = OrchestratorAgent(self.llm)
        self._orchestrators[session.session_id] = orchestrator

        # Select relevant emotions
        available = EmotionalAgentFactory.get_available_emotions()
        selected = await orchestrator.select_relevant_emotions(
            session.gathered_context, available
        )
        session.active_emotions = selected

        yield _sse("emotions_selected", {"emotions": selected})

        # Create emotion agent instances
        agents: dict[str, BaseEmotionalAgent] = {}
        for emotion_key in selected:
            agents[emotion_key] = EmotionalAgentFactory.create(emotion_key, self.llm)
        self._emotion_agents[session.session_id] = agents

        # Turn-by-turn dialogue
        for turn in range(MAX_EMOTION_TURNS):
            dialogue_text = self._format_dialogue(session.dialogue_transcript)

            next_speaker = await orchestrator.pick_next_speaker(
                session.gathered_context,
                dialogue_text,
                selected,
                turn,
            )

            if next_speaker is None:
                break

            if next_speaker not in agents:
                next_speaker = min(
                    selected,
                    key=lambda e: orchestrator.speak_counts.get(e, 0),
                )

            agent = agents[next_speaker]
            config = EMOTIONAL_AGENTS[next_speaker]

            yield _sse(
                "emotion_start",
                {"emotion": next_speaker, "name": config.name, "turn": turn},
            )

            full_text = ""
            async for token in agent.respond_to_situation(
                session.gathered_context, dialogue_text
            ):
                full_text += token
                yield _sse("token", {"text": token})

            # Skip blank responses (model ran out of tokens during reasoning)
            if not full_text.strip():
                logger.warning(f"Empty response from {next_speaker}, skipping")
                yield _sse("emotion_end", {"emotion": next_speaker})
                continue

            session.dialogue_transcript.append(
                {
                    "emotion": next_speaker,
                    "name": config.name,
                    "content": full_text,
                }
            )
            session.emotion_turn_count += 1

            yield _sse("emotion_end", {"emotion": next_speaker})

        # Summary phase
        session.phase = ConversationPhase.SUMMARY
        yield _sse("phase_change", {"phase": "summary"})

        async for event in self._run_summary(session):
            yield event

    async def _run_summary(
        self, session: Session
    ) -> AsyncGenerator[str, None]:
        summarizer = SummarizerAgent(self.llm)
        dialogue_text = self._format_dialogue(session.dialogue_transcript)

        yield _sse("summary_start", {})

        async for token in summarizer.summarize(
            session.gathered_context, dialogue_text
        ):
            yield _sse("token", {"text": token})

        yield _sse("summary_end", {})
        session.phase = ConversationPhase.COMPLETE
        yield _sse("conversation_end", {})

    def _format_dialogue(self, transcript: list[dict]) -> str:
        if not transcript:
            return ""
        return "\n".join(
            f"{entry['name']}: {entry['content']}" for entry in transcript
        )
