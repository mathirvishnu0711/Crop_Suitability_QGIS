"""Phase 11B — Rich conversation state per session."""
_sessions: dict[str, dict] = {}


def get_state(session_id: str) -> dict:
    if session_id not in _sessions:
        _sessions[session_id] = {
            "last_intent": None,
            "last_crop": None,
            "last_recommended_crop": None,
            "last_comparison_crop": None,
            "last_assistant_topic": None,
            "last_cell_id": None,
            "history": [],
        }
    return _sessions[session_id]


def update_state(session_id: str, intent: str, crop: str | None,
                 cell_id: int, recommended_crop: str | None = None,
                 comparison_crop: str | None = None):
    state = get_state(session_id)
    state["last_intent"] = intent
    if crop:
        state["last_crop"] = crop
    if recommended_crop:
        state["last_recommended_crop"] = recommended_crop
    if comparison_crop:
        state["last_comparison_crop"] = comparison_crop
    state["last_cell_id"] = cell_id
    state["last_assistant_topic"] = intent


def append_turn(session_id: str, role: str, content: str,
                cell_id: int | None = None):
    state = get_state(session_id)
    state["history"].append({
        "role": role, "content": content, "cell_id": cell_id,
    })


def clear_history(session_id: str):
    _sessions[session_id] = {
        "last_intent": None,
        "last_crop": None,
        "last_recommended_crop": None,
        "last_comparison_crop": None,
        "last_assistant_topic": None,
        "last_cell_id": None,
        "history": [],
    }
