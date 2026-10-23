"""Generate dataset_manifest.csv from actual files on disk"""
import csv
import json
from pathlib import Path
from datetime import datetime

PROJ = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")

manifest = []

def add(category, name, path_rel, file_type, status, notes=""):
    p = PROJ / path_rel
    size = p.stat().st_size if p.exists() else 0
    if size > 1024*1024:
        size_str = f"{size/1024/1024:.1f} MB"
    elif size > 1024:
        size_str = f"{size/1024:.1f} KB"
    else:
        size_str = f"{size} B"
    manifest.append({
        "category": category,
        "name": name,
        "path": path_rel,
        "file_type": file_type,
        "size": size_str,
        "status": status,
        "notes": notes,
    })

# Boundary
add("Boundary", "GADM 4.1 India", "data/raw/boundary/gadm41_IND.gpkg", "GeoPackage", "available", "Full India districts")
add("Boundary", "Coimbatore Official", "data/raw/boundary/coimbatore_district_official.geojson", "GeoJSON", "available", "3 taluks from GADM, 3820 sq km")
add("Boundary", "Coimbatore Official GPKG", "data/raw/boundary/coimbatore_district_official.gpkg", "GeoPackage", "available", "Same as geojson in GPKG format")
add("Boundary", "Coimbatore Boundary (small)", "data/raw/boundary/coimbatore_district_boundary.geojson", "GeoJSON", "available", "Simplified boundary")

# DEM
add("Terrain", "DEM (fixed, square pixels)", "data/raw/terrain/coimbatore_dem_fixed.tif", "GeoTIFF", "available", "256x583 px, 0.002037 deg, 44-2525m, mean=1806m")
add("Terrain", "DEM (original, asymmetric)", "data/raw/terrain/coimbatore_dem_aws_terrain.tif", "GeoTIFF", "available", "256x256 px, asymmetric resolution")
add("Terrain", "Elevation Estimate", "data/raw/terrain/coimbatore_elevation_estimate.tif", "GeoTIFF", "available", "36.6 MB, alternative elevation data")

# SoilGrids
soil_properties = {
    "phh2o": ("Soil pH", "pH units * 10"),
    "nitrogen": ("Total Nitrogen", "cg/kg (divide by 100 for g/kg)"),
    "soc": ("Soil Organic Carbon", "dg/kg (divide by 10 for g/kg)"),
    "sand": ("Sand Content", "g/kg (divide by 10 for %)"),
    "silt": ("Silt Content", "g/kg (divide by 10 for %)"),
    "clay": ("Clay Content", "g/kg (divide by 10 for %)"),
    "cec": ("Cation Exchange Capacity", "mmol/kg (divide by 10 for cmol/kg)"),
    "bdod": ("Bulk Density", "cg/cm3 (divide by 100 for g/cm3)"),
}
for prop, (name, units) in soil_properties.items():
    fname = f"soilgrids_{prop}_0_5cm.tif"
    add("Soil", f"SoilGrids {name} (0-5cm)", f"data/raw/soil/{fname}", "GeoTIFF", "available",
        f"Q0.5 median, EPSG:4326, 231x497 px, {units}")

# Climate - CHIRPS Monthly
chirps_dir = PROJ / "data" / "processed" / "climate" / "chirps_monthly_cropped"
chirps_files = sorted(chirps_dir.glob("chirps-v2.0.*.tif"))
add("Climate", f"CHIRPS Monthly Rainfall ({len(chirps_files)} files)",
    "data/processed/climate/chirps_monthly_cropped/", "GeoTIFF (directory)", "available",
    f"{len(chirps_files)} monthly files, 2015-01 to 2024-08, 14x27 px each, ~2.3 KB each")

# Climate - NASA POWER
add("Climate", "NASA POWER Monthly", "data/raw/climate/nasa_power/nasa_power_monthly.csv", "CSV", "available",
    "130 months, T2M/T2M_MAX/T2M_MIN/PRECTOTCORR/RH2M/SW_DWN")

# Climate - Open-Meteo Temperature
add("Climate", "Open-Meteo Daily Temperature", "data/raw/climate/temperature/open_meteo_daily_2015_2024.json", "JSON", "available",
    "10 years daily, T2M_MEAN/T2M_MAX/T2M_MIN")
add("Climate", "Open-Meteo Monthly Temperature", "data/raw/climate/temperature/open_meteo_monthly_temperature.csv", "CSV", "available",
    "120 months, t2m_mean_c/t2m_max_c/t2m_min_c")

# Crop Calendar
add("Crop Calendar", "Crop Calendar Coimbatore", "data/raw/crop_calendar/crop_calendar_coimbatore.csv", "CSV", "available",
    "25 entries, 19 crops, TNAU-based sowing/harvesting windows")

# Crop Statistics
add("Crop Statistics", "Coimbatore Crop Statistics", "data/raw/crop_statistics/coimbatore_crop_statistics.csv", "CSV", "available",
    "81 records, 10 crops, 5 years (2015/2018/2020/2022/2024), 3 seasons")

# Write manifest
csv_path = PROJ / "dataset_manifest.csv"
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["category", "name", "path", "file_type", "size", "status", "notes"])
    writer.writeheader()
    writer.writerows(manifest)

print(f"Generated dataset_manifest.csv with {len(manifest)} entries")
for m in manifest:
    print(f"  {m['category']:12s} | {m['name'][:40]:40s} | {m['status']}")
