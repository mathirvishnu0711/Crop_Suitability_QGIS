"""Phase 8 — Master cell endpoint."""
import pandas as pd
import numpy as np
from fastapi import APIRouter, HTTPException
from backend.app.core import data_loader
from backend.app.core.config import CROPS
from backend.app.services.recommendation_service import (
    get_long_term, get_seasonal, get_plant_now, get_explanation, get_ml_evidence
)

router = APIRouter()


@router.get("/api/v1/cells/{cell_id}")
def get_cell_summary(cell_id: int):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")
    idx = data_loader.get_cell_index(cell_id)
    if idx is None:
        raise HTTPException(status_code=404, detail=f"Cell {cell_id} not found")

    d = data_loader.get("df_feat").iloc[idx]
    env = {
        "soil_ph": float(d["soil_ph"]) if pd.notna(d["soil_ph"]) and abs(d["soil_ph"]) < 9000 else None,
        "soil_sand": float(d["soil_sand"]) if pd.notna(d["soil_sand"]) and abs(d["soil_sand"]) < 9000 else None,
        "soil_clay": float(d["soil_clay"]) if pd.notna(d["soil_clay"]) and abs(d["soil_clay"]) < 9000 else None,
        "soil_silt": float(d["soil_silt"]) if pd.notna(d["soil_silt"]) and abs(d["soil_silt"]) < 9000 else None,
        "slope_mean": float(d["slope_mean"]),
        "elevation_mean": float(d["elevation_mean"]),
        "rainfall_annual_mean": float(d["rainfall_annual_mean"]),
        "soil_nitrogen": float(d["soil_nitrogen"]) if pd.notna(d["soil_nitrogen"]) and abs(d["soil_nitrogen"]) < 9000 else None,
        "soil_soc": float(d["soil_soc"]) if pd.notna(d["soil_soc"]) and abs(d["soil_soc"]) < 9000 else None,
        "soil_cec": float(d["soil_cec"]) if pd.notna(d["soil_cec"]) and abs(d["soil_cec"]) < 9000 else None,
        "soil_bulk_density": float(d["soil_bulk_density"]) if pd.notna(d["soil_bulk_density"]) and abs(d["soil_bulk_density"]) < 9000 else None,
    }

    location = {
        "cell_id": cell_id,
        "latitude": float(data_loader.get("lat_real")[idx]),
        "longitude": float(data_loader.get("lon_real")[idx]),
        "x_utm": float(d["x_utm"]),
        "y_utm": float(d["y_utm"]),
        "resolution_m": 250,
    }

    long_term = get_long_term(cell_id)
    seasonal = get_seasonal(cell_id)
    plant_now = get_plant_now(cell_id)
    explanation = get_explanation(cell_id)
    maize_ml = get_ml_evidence(cell_id)

    return {
        "location": location,
        "environment": env,
        "long_term": long_term,
        "seasonal": seasonal,
        "plant_now": plant_now,
        "explanation": explanation,
        "maize_ml": maize_ml,
        "temporal_metadata": {
            "reference_year": 2026, "reference_month": 9,
            "rainfall_observed": "Jan-Aug 2026",
            "temperature_observed": "Jan-Jul 2026",
            "assessment_basis": "CLIMATOLOGY-BASED for future months",
            "note": "Not live weather data.",
        },
        "provenance": {
            "long_term": "Phase 4A+/4C",
            "seasonal": "Phase 5/5B",
            "explainability": "Phase 6",
            "what_if": "Phase 7",
            "maize_ml": "Phase 4B experimental",
        },
    }
