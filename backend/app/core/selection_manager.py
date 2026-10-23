"""Phase 8 — Selection manager for shared location state."""
import time
from typing import Optional

_selections = {}
_listeners = {}


def set_selection(session_id: str, cell_id: int, latitude: float, longitude: float):
    _selections[session_id] = {
        "session_id": session_id,
        "cell_id": cell_id,
        "latitude": latitude,
        "longitude": longitude,
        "selected_at": time.time(),
    }
    _notify(session_id, _selections[session_id])


def get_selection(session_id: str):
    return _selections.get(session_id)


def add_listener(session_id: str, listener):
    _listeners.setdefault(session_id, []).append(listener)


def remove_listener(session_id: str, listener):
    if session_id in _listeners:
        _listeners[session_id] = [l for l in _listeners[session_id] if l is not listener]


def _notify(session_id: str, data: dict):
    for listener in _listeners.get(session_id, []):
        try:
            listener(data)
        except Exception:
            pass
