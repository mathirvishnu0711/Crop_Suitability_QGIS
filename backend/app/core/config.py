"""Phase 8 — Backend configuration."""
import os
from pathlib import Path

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[3]))
DATA_DIR = PROJECT_ROOT / "data" / "processed"
FEATURES_PATH = DATA_DIR / "features" / "spatial_features_250m.parquet"
RECOMMENDATIONS_PATH = DATA_DIR / "suitability" / "crop_suitability_rankings_250m.parquet"
SEASONAL_PATH = DATA_DIR / "recommendations" / "crop_seasonal_recommendations_2026_250m.parquet"
EXPLANATIONS_PATH = DATA_DIR / "explainability" / "crop_component_explanations_250m.parquet"
IMPROVEMENTS_PATH = DATA_DIR / "decision_support" / "crop_improvement_potential_250m.parquet"
GRID_PATH = DATA_DIR / "grid" / "analysis_grid_template_250m.tif"
MASK_PATH = DATA_DIR / "masks" / "district_mask_250m.tif"
KB_PATH = PROJECT_ROOT / "data" / "knowledge" / "crop_requirements.json"
SUITABILITY_DIR = DATA_DIR / "suitability"
ML_EVIDENCE_PATH = DATA_DIR / "predictions" / "maize" / "maize_ml_environmental_evidence_250m.tif"
TEMP_DIR = DATA_DIR / "climate" / "temperature"

CROPS = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]
COMPONENT_KEYS = ["ph", "rainfall", "texture", "slope", "temperature"]
COMPONENT_NAMES = {"ph": "Soil pH", "rainfall": "Rainfall", "texture": "Soil Texture",
                   "slope": "Slope", "temperature": "Temperature"}

REFERENCE_YEAR = 2026
REFERENCE_MONTH = 9
GRID_RESOLUTION_M = 250
CRS_UTM = "EPSG:32643"
CRS_GEOG = "EPSG:4326"

HOST = "127.0.0.1"
PORT = 8000
