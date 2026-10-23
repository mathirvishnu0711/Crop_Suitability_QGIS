"""Phase 8 — WebSocket endpoint for selection broadcast."""
import asyncio
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from backend.app.core.selection_manager import add_listener, remove_listener

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/selection/{session_id}")
async def websocket_selection(websocket: WebSocket, session_id: str):
    await websocket.accept()
    loop = asyncio.get_running_loop()

    def on_selection(data):
        try:
            coroutine = websocket.send_json({"event": "location_selected", **data})
            asyncio.run_coroutine_threadsafe(coroutine, loop).result(timeout=5)
        except Exception as exc:
            logger.warning("WS send failed: %s", exc)

    add_listener(session_id, on_selection)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        remove_listener(session_id, on_selection)
