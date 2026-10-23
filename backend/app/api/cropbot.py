"""Phase 11B — CropBot chat API endpoint with cell provenance."""
import threading
from pydantic import BaseModel
from fastapi import APIRouter

from backend.app.cropbot.context_builder import build_cell_context
from backend.app.cropbot.intent_router import route_message
from backend.app.cropbot.conversation_manager import get_state, update_state, append_turn
from backend.app.cropbot.response_builder import build_response

router = APIRouter()
_locks: dict[str, threading.Lock] = {}


class CropBotRequest(BaseModel):
    session_id: str = "demo"
    message: str


class CropBotClearRequest(BaseModel):
    session_id: str = "demo"


def _get_lock(session_id: str) -> threading.Lock:
    if session_id not in _locks:
        _locks[session_id] = threading.Lock()
    return _locks[session_id]


@router.post("/api/v1/cropbot/chat")
async def cropbot_chat(req: CropBotRequest):
    lock = _get_lock(req.session_id)
    with lock:
        state = get_state(req.session_id)
        ctx = build_cell_context(req.session_id)

        if not ctx:
            return {
                "session_id": req.session_id,
                "cell_id": None,
                "intent": "no_selection",
                "answer": "Select a location on the map or in QGIS first.",
                "facts": {},
                "basis": [],
                "suggested_questions": [],
                "context_cell_id": None,
            }

        current_cell_id = ctx["cell_id"]
        current_recrop = (ctx.get("long_term") or {}).get("best_crop")

        cell_changed = (state.get("last_cell_id") is not None and
                        state["last_cell_id"] != current_cell_id)

        effective_state = dict(state) if not cell_changed else {
            "last_intent": state.get("last_intent"),
            "last_crop": None,
            "last_recommended_crop": state.get("last_recommended_crop"),
            "last_comparison_crop": state.get("last_comparison_crop"),
            "last_assistant_topic": state.get("last_assistant_topic"),
            "last_cell_id": state.get("last_cell_id"),
            "history": state.get("history", []),
        }

        intent, meta = route_message(
            req.message,
            state=effective_state,
            current_recommended_crop=current_recrop,
        )

        result = build_response(intent, ctx, meta)

        recrop_for_state = current_recrop
        comparison_crop = meta.get("crop_b") if intent == "compare_crops" else None

        update_state(
            req.session_id, intent, meta.get("crop"), current_cell_id,
            recommended_crop=recrop_for_state, comparison_crop=comparison_crop,
        )
        append_turn(req.session_id, "user", req.message, current_cell_id)
        append_turn(req.session_id, "assistant", result["answer"], current_cell_id)

    return {
        "session_id": req.session_id,
        "cell_id": current_cell_id,
        "intent": result["intent"],
        "answer": result["answer"],
        "facts": result.get("facts", {}),
        "basis": result.get("basis", []),
        "suggested_questions": result.get("suggested_questions", []),
        "context_cell_id": result.get("context_cell_id"),
    }


@router.post("/api/v1/cropbot/clear")
async def cropbot_clear(req: CropBotClearRequest):
    from backend.app.cropbot.conversation_manager import clear_history
    clear_history(req.session_id)
    return {"session_id": req.session_id, "status": "cleared"}
