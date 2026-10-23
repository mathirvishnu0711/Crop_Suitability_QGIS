"""Verify Coimbatore District boundary - investigate area discrepancy"""
import geopandas as gpd
import json
from pathlib import Path
import numpy as np

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"

print("=" * 70)
print("COIMBATORE DISTRICT BOUNDARY VERIFICATION")
print("=" * 70)

# 1. Load current GADM boundary
print("\n--- 1. Loading GADM boundary ---")
gadm_file = RAW_DIR / "boundary" / "coimbatore_district_official.geojson"
gdf = gpd.read_file(gadm_file)

print("Source: GADM 4.1")
print("File: {}".format(gadm_file.name))
print("CRS: {}".format(gdf.crs))
print("Features: {}".format(len(gdf)))
print("Columns: {}".format(list(gdf.columns)))

# Get all attributes
for col in gdf.columns:
    if col != 'geometry':
        print("  {}: {}".format(col, gdf[col].iloc[0]))

# 2. Calculate area in multiple CRS
print("\n--- 2. Area calculations ---")

# WGS84 geographic (approximate)
bounds = gdf.total_bounds
print("Bounding box (WGS84): [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
    bounds[0], bounds[1], bounds[2], bounds[3]))

# UTM Zone 43N (EPSG:32643) - appropriate for Tamil Nadu
gdf_utm = gdf.to_crs(epsg=32643)
area_utm = gdf_utm.geometry.area.sum() / 1e6  # sq km
print("Area (EPSG:32643 UTM 43N): {:.1f} sq km".format(area_utm))

# Also try India-specific projections
# EPSG:7755 (India LCC)
try:
    gdf_india = gdf.to_crs(epsg=7755)
    area_india = gdf_india.geometry.area.sum() / 1e6
    print("Area (EPSG:7755 India LCC): {:.1f} sq km".format(area_india))
except:
    print("Area (EPSG:7755): Could not calculate")

# Albers Equal Area for India
try:
    albers = "+proj=aea +lat_0=0 +lon_0=78 +lat_1=8 +lat_2=36 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"
    gdf_albers = gdf.to_crs(albers)
    area_albers = gdf_albers.geometry.area.sum() / 1e6
    print("Area (Albers Equal Area): {:.1f} sq km".format(area_albers))
except Exception as e:
    print("Area (Albers): Error - {}".format(e))

# 3. Check official reported area
print("\n--- 3. Official area comparison ---")
print("GADM reported area: {:.1f} sq km".format(area_utm))
print("Official Coimbatore District area: ~4,723 sq km")
print("Discrepancy: {:.1f} sq km ({:.1f}%)".format(
    4723 - area_utm, (4723 - area_utm) / 4723 * 100))

# 4. Check geometry
print("\n--- 4. Geometry checks ---")
print("Valid geometries: {}".format(gdf.geometry.is_valid.all()))
print("Geometry type: {}".format(gdf.geometry.type.unique()))

# Count vertices
total_vertices = sum(len(gdf.geometry.iloc[i].exterior.coords) for i in range(len(gdf)))
print("Total vertices: {}".format(total_vertices))

# 5. Compare with OpenStreetMap boundary
print("\n--- 5. Checking alternative boundary sources ---")
print("GADM 4.1 is derived from: https://gadm.org/")
print("GADM methodology: Compiled from multiple national sources")
print("Known issue: GADM boundaries may not reflect latest administrative changes")

# Save verification data
verification = {
    "source": "GADM 4.1 (UC Davis)",
    "source_url": "https://gadm.org/",
    "download_url": "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_IND.gpkg",
    "feature_name": "Coimbatore",
    "state": "Tamil Nadu",
    "country": "India",
    "hasc_code": gdf["HASC_2"].iloc[0] if "HASC_2" in gdf.columns else None,
    "gid": gdf["GID_2"].iloc[0] if "GID_2" in gdf.columns else None,
    "crs": str(gdf.crs),
    "geometry_type": str(gdf.geometry.type.iloc[0]),
    "valid_geometry": bool(gdf.geometry.is_valid.all()),
    "bbox_wgs84": {
        "minx": float(bounds[0]),
        "miny": float(bounds[1]),
        "maxx": float(bounds[2]),
        "maxy": float(bounds[3])
    },
    "area_calculated_utm43n_sq_km": round(area_utm, 1),
    "area_official_sq_km": 4723,
    "discrepancy_sq_km": round(4723 - area_utm, 1),
    "discrepancy_pct": round((4723 - area_utm) / 4723 * 100, 1),
    "vertices": total_vertices,
    "verification_notes": [
        "Area calculated using EPSG:32643 (UTM Zone 43N)",
        "Official area from Coimbatore District website: ~4,723 sq km",
        "GADM area is {:.1f}% smaller than official area".format((4723 - area_utm) / 4723 * 100),
        "Possible causes: (1) GADM uses older boundary, (2) Missing taluks, (3) Different definition of district area",
        "Need to compare with alternative sources"
    ]
}

# Save
with open(REPORTS_DIR / "boundary_verification_raw.json", 'w') as f:
    json.dump(verification, f, indent=2)

print("\n--- Verification data saved ---")
