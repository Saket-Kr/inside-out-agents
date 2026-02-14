import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ConversationPhase(str, Enum):
    GATHERING = "gathering"
    DIALOGUE = "dialogue"
    SUMMARY = "summary"
    COMPLETE = "complete"


@dataclass
class Session:
    session_id: str
    phase: ConversationPhase = ConversationPhase.GATHERING
    situation_description: str = ""
    gathered_context: str = ""
    gathering_turn_count: int = 0
    active_emotions: list[str] = field(default_factory=list)
    dialogue_transcript: list[dict[str, str]] = field(default_factory=list)
    emotion_turn_count: int = 0


class SessionManager:
    """In-memory session store."""

    def __init__(self):
        self._sessions: dict[str, Session] = {}

    def create_session(self) -> Session:
        session_id = str(uuid.uuid4())
        session = Session(session_id=session_id)
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[Session]:
        return self._sessions.get(session_id)

    def delete_session(self, session_id: str):
        self._sessions.pop(session_id, None)
