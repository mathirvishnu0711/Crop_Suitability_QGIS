"""Phase 11 — Builds authoritative cell context from existing services."""
from backend.app.core.selection_manager import get_selection
from backend.app.services.recommendation_service import (
    get_long_term, get_seasonal, get_plant_now, get_explanation, get_ml_evidence,
)


def build_cell_context(session_id: str) -> dict | None:
    sel = get_selection(session_id)
    if not sel:
        return None
    cell_id = sel["cell_id"]
    long_term = get_long_term(cell_id)
    seasonal = get_seasonal(cell_id)
    plant_now = get_plant_now(cell_id)
    explanation = get_explanation(cell_id)
    maize_ml = get_ml_evidence(cell_id)
    return {
        "cell_id": cell_id,
        "latitude": sel["latitude"],
        "longitude": sel["longitude"],
        "long_term": long_term,
        "seasonal": seasonal,
        "plant_now": plant_now,
        "explanation": explanation,
        "maize_ml": maize_ml,
    }
