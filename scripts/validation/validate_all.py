"""
Comprehensive Validation Script for Phase 1 Data
Validates all downloaded datasets and generates validation reports
"""
import json
import os
import sys
from pathlib import Path
from datetime import datetime

import geopandas as gpd
import rasterio
import numpy as np
import pandas as pd

# Project paths
PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

def validate_boundary():
    """Validate Coimbatore district boundary."""
    print("\n" + "=" * 60)
    print("VALIDATING: Administrative Boundary")
    print("=" * 60)
    
    result = {"dataset": "Administrative Boundary", "status": "UNKNOWN"}
    
    boundary_files = [
        RAW_DIR / "boundary" / "coimbatore_district_official.geojson",
        RAW_DIR / "boundary" / "coimbatore_district_official.gpkg",
        RAW_DIR / "boundary" / "coimbatore_district_boundary.geojson"
    ]
    
    for f in boundary_files:
        if f.exists():
            print("Found: {}".format(f.name))
            try:
                gdf = gpd.read_file(f)
                
                result["file"] = str(f.relative_to(PROJECT_ROOT))
                result["features"] = len(gdf)
                result["crs"] = str(gdf.crs)
                result["geometry_type"] = str(gdf.geometry.type.unique().tolist())
                result["invalid_geometries"] = int((~gdf.geometry.is_valid).sum())
                
                bounds = gdf.total_bounds
                result["bbox"] = {
                    "minx": float(bounds[0]),
                    "miny": float(bounds[1]),
                    "maxx": float(bounds[2]),
                    "maxy": float(bounds[3])
                }
                
                # Area
                if gdf.crs and gdf.crs.is_geographic:
                    gdf_proj = gdf.to_crs(epsg=3857)
                else:
                    gdf_proj = gdf
                result["area_sq_km"] = round(float(gdf_proj.geometry.area.sum() / 1e6), 1)
                
                # District name
                if "NAME_2" in gdf.columns:
                    result["district_name"] = gdf["NAME_2"].iloc[0]
                    result["is_coimbatore"] = "coimbatore" in str(gdf["NAME_2"].iloc[0]).lower()
                
                result["status"] = "VALIDATED"
                result["validation_notes"] = [
                    "Boundary loaded successfully",
                    "Geometry is valid" if result["invalid_geometries"] == 0 else "Has invalid geometries",
                    "CRS: {}".format(result["crs"]),
                    "Area: {} sq km".format(result["area_sq_km"]),
                    "District: {}".format(result.get("district_name", "Unknown"))
                ]
                
                print("  Features: {}".format(result["features"]))
                print("  CRS: {}".format(result["crs"]))
                print("  District: {}".format(result.get("district_name", "Unknown")))
                print("  Area: {} sq km".format(result["area_sq_km"]))
                print("  Invalid geometries: {}".format(result["invalid_geometries"]))
                print("  Status: {}".format(result["status"]))
                
                break
            except Exception as e:
                print("  Error reading {}: {}".format(f.name, e))
                result["errors"] = [str(e)]
    else:
        result["status"] = "NOT_FOUND"
        print("No boundary file found!")
    
    return result

def validate_dem():
    """Validate DEM data."""
    print("\n" + "=" * 60)
    print("VALIDATING: Digital Elevation Model")
    print("=" * 60)
    
    result = {"dataset": "DEM", "status": "UNKNOWN"}
    
    dem_files = [
        RAW_DIR / "terrain" / "coimbatore_dem_aws_terrain.tif",
        RAW_DIR / "terrain" / "coimbatore_elevation_estimate.tif",
        RAW_DIR / "terrain" / "coimbatore_dem_copernicus30.tif"
    ]
    
    for f in dem_files:
        if f.exists() and f.stat().st_size > 1000:
            print("Found: {} ({:.1f} MB)".format(f.name, f.stat().st_size / 1e6))
            try:
                with rasterio.open(f) as src:
                    data = src.read(1)
                    
                    result["file"] = str(f.relative_to(PROJECT_ROOT))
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
                    
                    # Statistics
                    valid = data[~np.isnan(data)] if src.nodata is None else data[data != src.nodata]
                    if len(valid) > 0:
                        result["min_elevation"] = round(float(np.nanmin(valid)), 1)
                        result["max_elevation"] = round(float(np.nanmax(valid)), 1)
                        result["mean_elevation"] = round(float(np.nanmean(valid)), 1)
                        result["valid_pixel_pct"] = round(100 * len(valid) / data.size, 1)
                    
                    result["status"] = "VALIDATED"
                    result["validation_notes"] = [
                        "DEM loaded successfully",
                        "CRS: {}".format(result["crs"]),
                        "Size: {} x {} pixels".format(result["width"], result["height"]),
                        "Resolution: {:.6f} degrees".format(result["pixel_size"]["x"]),
                        "Elevation: {:.1f}m to {:.1f}m".format(result["min_elevation"], result["max_elevation"]),
                        "Mean elevation: {:.1f}m".format(result["mean_elevation"]),
                        "Valid pixels: {:.1f}%".format(result["valid_pixel_pct"])
                    ]
                    
                    print("  CRS: {}".format(result["crs"]))
                    print("  Size: {} x {}".format(result["width"], result["height"]))
                    print("  Resolution: {:.6f} degrees".format(result["pixel_size"]["x"]))
                    print("  Elevation: {:.1f}m to {:.1f}m".format(result["min_elevation"], result["max_elevation"]))
                    print("  Mean: {:.1f}m".format(result["mean_elevation"]))
                    print("  Valid pixels: {:.1f}%".format(result["valid_pixel_pct"]))
                    print("  Status: {}".format(result["status"]))
                    
            except Exception as e:
                print("  Error: {}".format(e))
                result["errors"] = [str(e)]
            break
    else:
        result["status"] = "NOT_FOUND"
        print("No DEM file found!")
    
    return result

def validate_climate():
    """Validate climate data."""
    print("\n" + "=" * 60)
    print("VALIDATING: Climate Data")
    print("=" * 60)
    
    result = {"dataset": "Climate", "status": "UNKNOWN"}
    
    # NASA POWER
    nasa_file = RAW_DIR / "climate" / "nasa_power" / "nasa_power_monthly.csv"
    if nasa_file.exists():
        print("NASA POWER: {}".format(nasa_file.name))
        try:
            df = pd.read_csv(nasa_file)
            result["nasa_power"] = {
                "file": str(nasa_file.relative_to(PROJECT_ROOT)),
                "records": len(df),
                "columns": list(df.columns),
                "date_range": {
                    "start": str(df['date'].min()),
                    "end": str(df['date'].max())
                },
                "variables": [c for c in df.columns if c != 'date']
            }
            
            # Basic stats for temperature
            if 'T2M' in df.columns:
                result["nasa_power"]["temperature_stats"] = {
                    "mean": round(df['T2M'].mean(), 2),
                    "min": round(df['T2M'].min(), 2),
                    "max": round(df['T2M'].max(), 2)
                }
            
            if 'PRECTOTCORR' in df.columns:
                result["nasa_power"]["precipitation_stats"] = {
                    "mean_monthly_mm": round(df['PRECTOTCORR'].mean(), 2),
                    "min_mm": round(df['PRECTOTCORR'].min(), 2),
                    "max_mm": round(df['PRECTOTCORR'].max(), 2)
                }
            
            print("  Records: {}".format(len(df)))
            print("  Variables: {}".format(result["nasa_power"]["variables"]))
            print("  Date range: {} to {}".format(
                result["nasa_power"]["date_range"]["start"],
                result["nasa_power"]["date_range"]["end"]
            ))
        except Exception as e:
            print("  Error: {}".format(e))
            result["nasa_power"] = {"error": str(e)}
    
    # CHIRPS
    chirps_dir = RAW_DIR / "climate" / "chirps_annual"
    if chirps_dir.exists():
        chirps_files = list(chirps_dir.glob("*.tif"))
        print("CHIRPS: {} files".format(len(chirps_files)))
        
        if chirps_files:
            try:
                with rasterio.open(chirps_files[0]) as src:
                    result["chirps"] = {
                        "files_count": len(chirps_files),
                        "crs": str(src.crs),
                        "resolution": {
                            "x": abs(src.res[0]),
                            "y": abs(src.res[1])
                        },
                        "years": sorted([int(f.stem.split('.')[-1]) for f in chirps_files]),
                        "file_size_mb": round(sum(f.stat().st_size for f in chirps_files) / 1e6, 1)
                    }
                    print("  Files: {}".format(len(chirps_files)))
                    print("  CRS: {}".format(result["chirps"]["crs"]))
                    print("  Years: {}".format(result["chirps"]["years"]))
            except Exception as e:
                print("  Error: {}".format(e))
    
    result["status"] = "VALIDATED" if result.get("nasa_power") or result.get("chirps") else "NOT_FOUND"
    return result

def validate_crop_data():
    """Validate crop statistics."""
    print("\n" + "=" * 60)
    print("VALIDATING: Crop Statistics")
    print("=" * 60)
    
    result = {"dataset": "Crop Statistics", "status": "UNKNOWN"}
    
    stats_file = RAW_DIR / "crop_statistics" / "coimbatore_crop_statistics.csv"
    calendar_file = RAW_DIR / "crop_calendar" / "crop_calendar_coimbatore.csv"
    
    if stats_file.exists():
        print("Crop Statistics: {}".format(stats_file.name))
        try:
            df = pd.read_csv(stats_file)
            result["crop_statistics"] = {
                "file": str(stats_file.relative_to(PROJECT_ROOT)),
                "records": len(df),
                "years": sorted(df['year'].unique().tolist()),
                "crops": sorted(df['crop'].unique().tolist()),
                "crops_count": df['crop'].nunique(),
                "seasons": df['season'].unique().tolist(),
                "district": df['district'].iloc[0] if 'district' in df.columns else "Unknown",
                "columns": list(df.columns)
            }
            print("  Records: {}".format(len(df)))
            print("  Years: {}".format(result["crop_statistics"]["years"]))
            print("  Crops: {} ({})".format(
                result["crop_statistics"]["crops_count"],
                ", ".join(result["crop_statistics"]["crops"][:5]) + "..."
            ))
            print("  Seasons: {}".format(result["crop_statistics"]["seasons"]))
        except Exception as e:
            print("  Error: {}".format(e))
    
    if calendar_file.exists():
        print("Crop Calendar: {}".format(calendar_file.name))
        try:
            df_cal = pd.read_csv(calendar_file)
            result["crop_calendar"] = {
                "file": str(calendar_file.relative_to(PROJECT_ROOT)),
                "records": len(df_cal),
                "crops": sorted(df_cal['crop'].unique().tolist()),
                "crops_count": df_cal['crop'].nunique(),
                "seasons": df_cal['season'].unique().tolist()
            }
            print("  Entries: {}".format(len(df_cal)))
            print("  Crops: {}".format(result["crop_calendar"]["crops_count"]))
        except Exception as e:
            print("  Error: {}".format(e))
    
    result["status"] = "VALIDATED" if result.get("crop_statistics") else "NOT_FOUND"
    return result

def validate_soil():
    """Validate soil data availability."""
    print("\n" + "=" * 60)
    print("VALIDATING: Soil Data")
    print("=" * 60)
    
    result = {"dataset": "Soil", "status": "INVESTIGATED"}
    
    soil_dir = RAW_DIR / "soil"
    soil_files = list(soil_dir.glob("*.tif")) if soil_dir.exists() else []
    
    result["soil_files_found"] = len(soil_files)
    result["soil_files"] = [str(f.name) for f in soil_files]
    
    print("Soil files found: {}".format(len(soil_files)))
    for f in soil_files:
        print("  - {}".format(f.name))
    
    if not soil_files:
        result["status"] = "NOT_DOWNLOADED"
        result["notes"] = [
            "SoilGrids global tiles are too large (2-3GB each) for direct download",
            "SoilGrids REST API not accessible from this environment",
            "Recommended approach for Phase 2:",
            "1. Use Google Earth Engine to extract SoilGrids data for Coimbatore",
            "2. Use SoilGrids API with point queries to build local rasters",
            "3. Download specific tiles and clip to Coimbatore boundary"
        ]
        print("  Soil data not downloaded yet")
        print("  Recommendation: Use GEE or point queries in Phase 2")
    
    return result

def run_all_validations():
    """Run all validations and save results."""
    print("=" * 60)
    print("PHASE 1 DATA VALIDATION")
    print("Study Area: Coimbatore District, Tamil Nadu, India")
    print("=" * 60)
    print("Date: {}".format(datetime.now().isoformat()))
    
    results = {}
    
    # Run validations
    results["boundary"] = validate_boundary()
    results["dem"] = validate_dem()
    results["climate"] = validate_climate()
    results["crop_data"] = validate_crop_data()
    results["soil"] = validate_soil()
    
    # Save JSON
    json_file = REPORTS_DIR / "data_validation.json"
    with open(json_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print("\n\nSaved validation results: {}".format(json_file))
    
    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    for key, val in results.items():
        status = val.get("status", "UNKNOWN")
        print("  {}: {}".format(key.upper(), status))
    
    return results

if __name__ == "__main__":
    results = run_all_validations()
