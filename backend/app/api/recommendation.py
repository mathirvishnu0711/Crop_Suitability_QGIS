"""Phase 8 — Recommendation endpoint."""
import traceback
from fastapi import APIRouter, HTTPException
from backend.app.schemas.schemas import RecommendRequest
from backend.app.core import data_loader
from backend.app.services.recommendation_service import (
    get_long_term, get_seasonal, get_plant_now, get_explanation, get_ml_evidence
)

router = APIRouter()


@router.post("/api/v1/recommend")
def recommend(req: RecommendRequest):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")

    cell_id = req.cell_id
    if cell_id is None and req.latitude is not None and req.longitude is not None:
        cell_id = data_loader.resolve_latlon_to_cell(req.latitude, req.longitude)
        if cell_id is None:
            raise HTTPException(status_code=404, detail="Coordinates outside Coimbatore District")
    if cell_id is None:
        raise HTTPException(status_code=400, detail="Provide cell_id or latitude+longitude")

    idx = data_loader.get_cell_index(cell_id)
    if idx is None:
        raise HTTPException(status_code=404, detail=f"Cell {cell_id} not found")

    try:
        long_term = get_long_term(cell_id)
        seasonal = get_seasonal(cell_id)
        plant_now = get_plant_now(cell_id)
        explanation = get_explanation(cell_id)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

    best = long_term["best_crop"]
    alts = []
    alt_keys = [("second_crop", "second_score"), ("third_crop", "third_score")]
    for key, score_key in alt_keys:
        if long_term.get(key):
            alts.append({"crop": long_term[key], "score": long_term[score_key]})

    return {
        "cell_id": cell_id,
        "long_term_recommendation": {
            "best_crop": best, "score": long_term["best_score"],
            "alternatives": alts,
            "confidence": long_term["ranking_confidence"],
            "margin": long_term["ranking_margin"],
        },
        "seasonal_recommendation": seasonal,
        "plant_now_recommendation": plant_now,
        "explanation": explanation,
        "limitations": (
            "This is an agronomic suitability comparison. "
            "It does not predict yield, profitability, or economic outcomes."
        ),
        "provenance": {
            "long_term": "Phase 4A+/4C",
            "seasonal": "Phase 5/5B",
            "plant_now": "Phase 5B",
            "explanation": "Phase 6",
        },
    }
