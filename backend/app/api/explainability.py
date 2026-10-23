"""Phase 8 — Explainability endpoint."""
from fastapi import APIRouter, HTTPException
from backend.app.schemas.schemas import ExplainRequest
from backend.app.core import data_loader
from backend.app.services.recommendation_service import get_explanation, get_ml_evidence, get_seasonal, get_plant_now

router = APIRouter()


@router.post("/api/v1/explain")
def explain(req: ExplainRequest):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")

    idx = data_loader.get_cell_index(req.cell_id)
    if idx is None:
        raise HTTPException(status_code=404, detail=f"Cell {req.cell_id} not found")

    mode = req.mode
    if mode == "why_best_crop":
        return {"cell_id": req.cell_id, "mode": mode, "explanation": get_explanation(req.cell_id)}
    elif mode == "limiting_factors":
        expl = get_explanation(req.cell_id)
        return {"cell_id": req.cell_id, "mode": mode, "limiting_factors": expl["limiting_factors"],
                "component_scores": expl["component_scores"]}
    elif mode == "seasonal_difference":
        return {"cell_id": req.cell_id, "mode": mode, "seasonal": get_seasonal(req.cell_id)}
    elif mode == "plant_now":
        return {"cell_id": req.cell_id, "mode": mode, "plant_now": get_plant_now(req.cell_id)}
    elif mode == "maize_ml":
        return {"cell_id": req.cell_id, "mode": mode, "maize_ml": get_ml_evidence(req.cell_id)}
    else:
        raise HTTPException(status_code=400, detail=f"Unknown mode: {mode}. Use: why_best_crop, limiting_factors, seasonal_difference, plant_now, maize_ml")
