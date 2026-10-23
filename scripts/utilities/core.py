"""
Core utility functions for Crop Suitability Project.
Phase 1: Data Acquisition and Validation
"""
import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

import geopandas as gpd
import rasterio
import pandas as pd
import numpy as np
from shapely.geometry import box

# Project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
METADATA_DIR = DATA_DIR / "metadata"
REPORTS_DIR = PROJECT_ROOT / "reports"
LOGS_DIR = PROJECT_ROOT / "logs"

# Coimbatore approximate bounding box (from known geography)
COIMBATORE_BBOX = {
    "min_lon": 76.5,
    "max_lon": 77.5,
    "min_lat": 10.8,
    "max_lat": 11.5
}

COIMBATORE_CENTER = {
    "lon": 76.95,
    "lat": 11.15
}

def setup_logging(name: str, log_dir: Path = None) -> logging.Logger:
    """Setup logging for a script."""
    if log_dir is None:
        log_dir = LOGS_DIR
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)
    
    # File handler
    log_file = log_dir / f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    return logger

def get_coimbatore_boundary() -> gpd.GeoDataFrame:
    """Load Coimbatore boundary from downloaded files."""
    boundary_dir = RAW_DIR / "boundary"
    for ext in ["*.gpkg", "*.geojson", "*.shp"]:
        files = list(boundary_dir.glob(ext))
        if files:
            return gpd.read_file(files[0])
    raise FileNotFoundError("Coimbatore boundary not found")

def calculate_bbox(gdf: gpd.GeoDataFrame, buffer_deg: float = 0.05) -> dict:
    """Calculate bounding box with optional buffer."""
    bounds = gdf.total_bounds  # [minx, miny, maxx, maxy]
    return {
        "min_lon": bounds[0] - buffer_deg,
        "max_lon": bounds[2] + buffer_deg,
        "min_lat": bounds[1] - buffer_deg,
        "max_lat": bounds[3] + buffer_deg
    }

def validate_vector(filepath: Path, expected_name: str = None) -> dict:
    """Validate a vector dataset."""
    result = {
        "file_exists": filepath.exists(),
        "readable": False,
        "feature_count": 0,
        "crs": None,
        "geometry_type": None,
        "invalid_geometries": 0,
        "bbox": None,
        "area_sq_km": None,
        "errors": []
    }
    
    if not result["file_exists"]:
        result["errors"].append(f"File not found: {filepath}")
        return result
    
    try:
        gdf = gpd.read_file(filepath)
        result["readable"] = True
        result["feature_count"] = len(gdf)
        result["crs"] = str(gdf.crs)
        result["geometry_type"] = str(gdf.geometry.type.unique())
        
        # Check for invalid geometries
        invalid = ~gdf.geometry.is_valid
        result["invalid_geometries"] = int(invalid.sum())
        
        # Bounding box
        bounds = gdf.total_bounds
        result["bbox"] = {
            "minx": float(bounds[0]),
            "miny": float(bounds[1]),
            "maxx": float(bounds[2]),
            "maxy": float(bounds[3])
        }
        
        # Area in sq km (approximate)
        if gdf.crs and gdf.crs.is_geographic:
            gdf_proj = gdf.to_crs(epsg=3857)
        else:
            gdf_proj = gdf
        result["area_sq_km"] = float(gdf_proj.geometry.area.sum() / 1e6)
        
        # Check district name if expected
        if expected_name:
            name_cols = [c for c in gdf.columns if 'name' in c.lower() or 'district' in c.lower()]
            if name_cols:
                found_names = gdf[name_cols[0]].str.lower().unique()
                result["district_name_match"] = any(expected_name.lower() in str(n) for n in found_names)
            else:
                result["district_name_match"] = None
                
    except Exception as e:
        result["errors"].append(str(e))
    
    return result

def validate_raster(filepath: Path) -> dict:
    """Validate a raster dataset."""
    result = {
        "file_exists": filepath.exists(),
        "readable": False,
        "crs": None,
        "width": None,
        "height": None,
        "pixel_size": None,
        "bounds": None,
        "nodata": None,
        "dtype": None,
        "min_value": None,
        "max_value": None,
        "mean_value": None,
        "valid_pixel_pct": None,
        "errors": []
    }
    
    if not result["file_exists"]:
        result["errors"].append(f"File not found: {filepath}")
        return result
    
    try:
        with rasterio.open(filepath) as src:
            result["readable"] = True
            result["crs"] = str(src.crs)
            result["width"] = src.width
            result["height"] = src.height
            result["pixel_size"] = {
                "x": abs(src.res[0]),
                "y": abs(src.res[1])
            }
            result["bounds"] = {
                "minx": float(src.bounds.left),
                "miny": float(src.bounds.bottom),
                "maxx": float(src.bounds.right),
                "maxy": float(src.bounds.top)
            }
            result["nodata"] = src.nodata
            result["dtype"] = str(src.dtypes[0])
            
            # Read data for statistics
            data = src.read(1)
            if src.nodata is not None:
                valid_mask = data != src.nodata
            else:
                valid_mask = ~np.isnan(data)
            
            valid_data = data[valid_mask]
            if len(valid_data) > 0:
                result["min_value"] = float(np.nanmin(valid_data))
                result["max_value"] = float(np.nanmax(valid_data))
                result["mean_value"] = float(np.nanmean(valid_data))
                result["valid_pixel_pct"] = float(100 * len(valid_data) / data.size)
            else:
                result["valid_pixel_pct"] = 0.0
                
    except Exception as e:
        result["errors"].append(str(e))
    
    return result

def validate_tabular(filepath: Path, date_col: str = None) -> dict:
    """Validate a tabular dataset."""
    result = {
        "file_exists": filepath.exists(),
        "readable": False,
        "row_count": 0,
        "columns": [],
        "null_counts": {},
        "duplicate_rows": 0,
        "temporal_range": None,
        "errors": []
    }
    
    if not result["file_exists"]:
        result["errors"].append(f"File not found: {filepath}")
        return result
    
    try:
        if filepath.suffix.lower() == '.csv':
            df = pd.read_csv(filepath)
        elif filepath.suffix.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(filepath)
        else:
            result["errors"].append(f"Unsupported format: {filepath.suffix}")
            return result
        
        result["readable"] = True
        result["row_count"] = len(df)
        result["columns"] = list(df.columns)
        result["null_counts"] = df.isnull().sum().to_dict()
        result["duplicate_rows"] = int(df.duplicated().sum())
        
        if date_col and date_col in df.columns:
            try:
                dates = pd.to_datetime(df[date_col])
                result["temporal_range"] = {
                    "start": str(dates.min()),
                    "end": str(dates.max())
                }
            except:
                pass
                
    except Exception as e:
        result["errors"].append(str(e))
    
    return result

def save_validation_report(results: dict, output_path: Path):
    """Save validation results to JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)

def file_already_downloaded(filepath: Path, min_size_kb: int = 10) -> bool:
    """Check if a file already exists and is reasonably sized."""
    if filepath.exists():
        size_kb = filepath.stat().st_size / 1024
        return size_kb >= min_size_kb
    return False

if __name__ == "__main__":
    print("Core utilities loaded successfully")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Data directory: {DATA_DIR}")
