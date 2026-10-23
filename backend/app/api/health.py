"""Phase 8 — Health endpoint."""
from fastapi import APIRouter
from backend.app.core import data_loader
from backend.app.core.config import CROPS

router = APIRouter()


@router.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "project": "ML-Based Crop Suitability Prediction — Coimbatore District",
        "data_ready": data_loader.is_ready(),
        "supported_crops": CROPS,
        "available_modules": ["recommendation", "seasonal", "explainability",
                              "what_if", "comparison", "improvements", "selection"],
        "reference_year": 2026,
        "reference_month": 9,
        "grid_resolution_m": 250,
    }
