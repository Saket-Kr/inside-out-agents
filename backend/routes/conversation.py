import json

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from backend.core.models import MessageRequest, StartRequest

router = APIRouter()


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("/api/start")
async def start_conversation(req: StartRequest, request: Request):
    """Create a session and begin gathering context via SSE stream."""
    service = request.app.state.conversation_service
    session_manager = request.app.state.session_manager

    session = session_manager.create_session()
    session.situation_description = req.situation

    async def event_stream():
        yield _sse("session_created", {"session_id": session.session_id})
        yield _sse("phase_change", {"phase": "gathering"})
        async for event in service.handle_user_message(
            session.session_id, req.situation
        ):
            yield event

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/api/message")
async def send_message(req: MessageRequest, request: Request):
    """Send a follow-up message during the gathering phase."""
    service = request.app.state.conversation_service

    async def event_stream():
        async for event in service.handle_user_message(
            req.session_id, req.message
        ):
            yield event

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
