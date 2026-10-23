"""Phase 8 — Pydantic schemas for API requests/responses."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class LocationRequest(BaseModel):
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    x: Optional[float] = None
    y: Optional[float] = None
    cell_id: Optional[int] = None


class LocationResponse(BaseModel):
    cell_id: int
    latitude: float
    longitude: float
    x_utm: float
    y_utm: float
    inside_study_area: bool
    valid_environmental_cell: bool
    grid_resolution_m: int = 250


class EnvironmentData(BaseModel):
    soil_ph: Optional[float] = None
    soil_sand: Optional[float] = None
    soil_clay: Optional[float] = None
    soil_silt: Optional[float] = None
    slope_mean: Optional[float] = None
    elevation_mean: Optional[float] = None
    rainfall_annual_mean: Optional[float] = None
    soil_nitrogen: Optional[float] = None
    soil_soc: Optional[float] = None
    soil_cec: Optional[float] = None
    soil_bulk_density: Optional[float] = None


class CropScore(BaseModel):
    crop: str
    score: float


class PlantNowInfo(BaseModel):
    plant_now_eligible: bool
    planting_status: str
    next_window: str
    next_window_year: Optional[int] = None


class CellSummary(BaseModel):
    location: Dict[str, Any]
    environment: EnvironmentData
    long_term: Dict[str, Any]
    seasonal: Dict[str, Any]
    plant_now: Dict[str, Any]
    explanation: Dict[str, Any]
    maize_ml: Dict[str, Any]


class RecommendRequest(BaseModel):
    cell_id: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class CompareRequest(BaseModel):
    cell_id: int
    crop_a: str
    crop_b: str


class WhatIfRequest(BaseModel):
    cell_id: int
    crop: str
    overrides: Dict[str, float] = {}


class ImprovementRequest(BaseModel):
    cell_id: int
    crop: str


class ExplainRequest(BaseModel):
    cell_id: int
    mode: str = "why_best_crop"


class SelectionRequest(BaseModel):
    session_id: str
    cell_id: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class SelectionResponse(BaseModel):
    session_id: str
    cell_id: int
    latitude: float
    longitude: float
    selected_at: float
