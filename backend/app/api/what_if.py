"""Phase 8 — What-if and comparison endpoints."""
from fastapi import APIRouter, HTTPException
from backend.app.schemas.schemas import WhatIfRequest, CompareRequest, ImprovementRequest
from backend.app.core import data_loader
from backend.app.services.recommendation_service import compare_crops, get_improvements
from backend.app.services.what_if_service import evaluate_what_if
from backend.app.core.config import CROPS

router = APIRouter()

VALID_SCENARIO_VARS = {"soil_ph", "rainfall", "slope", "temperature"}


@router.post("/api/v1/what-if")
def what_if(req: WhatIfRequest):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")
    if req.crop not in CROPS:
        raise HTTPException(status_code=400, detail=f"Invalid crop: {req.crop}. Use: {CROPS}")
    invalid = set(req.overrides.keys()) - VALID_SCENARIO_VARS
    if invalid:
        raise HTTPException(status_code=400, detail=f"Invalid scenario variables: {invalid}. Valid: {VALID_SCENARIO_VARS}")
    result = evaluate_what_if(req.cell_id, req.crop, req.overrides)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Cell {req.cell_id} not found")
    return result


@router.post("/api/v1/compare-crops")
def compare(req: CompareRequest):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")
    if req.crop_a not in CROPS:
        raise HTTPException(status_code=400, detail=f"Invalid crop_a: {req.crop_a}")
    if req.crop_b not in CROPS:
        raise HTTPException(status_code=400, detail=f"Invalid crop_b: {req.crop_b}")
    result = compare_crops(req.cell_id, req.crop_a, req.crop_b)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Cell {req.cell_id} not found")
    return result


@router.post("/api/v1/improvements")
def improvements(req: ImprovementRequest):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")
    if req.crop not in CROPS:
        raise HTTPException(status_code=400, detail=f"Invalid crop: {req.crop}")
    result = get_improvements(req.cell_id, req.crop)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Cell {req.cell_id} not found")
    return result
