from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.routes.conversation import router as conversation_router
from backend.routes.health import router as health_router
from backend.services.conversation_service import ConversationService
from backend.services.llm_client import LLMClient
from backend.session.manager import SessionManager

# Import all emotion modules to trigger self-registration with the factory
import backend.agents.emotional.anger  # noqa: F401
import backend.agents.emotional.anxiety  # noqa: F401
import backend.agents.emotional.curiosity  # noqa: F401
import backend.agents.emotional.embarrassment  # noqa: F401
import backend.agents.emotional.gratitude  # noqa: F401
import backend.agents.emotional.guilt  # noqa: F401
import backend.agents.emotional.happiness  # noqa: F401
import backend.agents.emotional.jealousy  # noqa: F401
import backend.agents.emotional.nostalgia  # noqa: F401
import backend.agents.emotional.optimism  # noqa: F401
import backend.agents.emotional.pessimism  # noqa: F401
import backend.agents.emotional.pride  # noqa: F401
import backend.agents.emotional.sadness  # noqa: F401

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"


def create_app() -> FastAPI:
    app = FastAPI(title="Inside Out Agents", version="2.0.0")

    # Shared services
    llm_client = LLMClient()
    session_manager = SessionManager()
    conversation_service = ConversationService(llm_client, session_manager)

    app.state.llm_client = llm_client
    app.state.session_manager = session_manager
    app.state.conversation_service = conversation_service

    # Routes
    app.include_router(conversation_router)
    app.include_router(health_router)

    # Serve frontend
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    async def index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    return app
