"""Validate the Nominatim Coimbatore boundary"""
import geopandas as gpd
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary"

# Load the Nominatim boundary
gdf = gpd.read_file(f"{proj}/coimbatore_district_nominatim.geojson")
print("=== Nominatim Boundary ===")
print(f"  Features: {len(gdf)}")
print(f"  CRS: {gdf.crs}")
print(f"  Columns: {list(gdf.columns)}")
print(f"  Geometry type: {gdf.geometry.geom_type.values}")

# Area in UTM 43N
gdf_utm = gdf.to_crs(epsg=32643)
area = gdf_utm.geometry.area.sum() / 1e6
print(f"  Area (EPSG:32643): {area:,.1f} sq km")

# Bounds
bounds = gdf.total_bounds
print(f"  Bounds: {bounds}")

# Check validity
print(f"  Is valid: {gdf.is_valid.all()}")
if not gdf.is_valid.all():
    gdf = gdf.make_valid()
    print(f"  Fixed validity")

# Fix any geometry issues
gdf["geometry"] = gdf.geometry.buffer(0)

# Check for self-intersections
from shapely.validation import explain_validity
for i, row in gdf.iterrows():
    v = explain_validity(row.geometry)
    print(f"  Validity: {v}")

# Compare with official area
official_area = 4723
diff_pct = abs(area - official_area) / official_area * 100
print(f"\n  Official area: ~{official_area} sq km")
print(f"  Difference: {abs(area - official_area):,.1f} sq km ({diff_pct:.1f}%)")

if diff_pct < 5:
    print("  VERDICT: ACCEPTABLE (within 5% of official)")
else:
    print("  VERDICT: CHECK FURTHER")

# Save as the new official boundary
outpath = f"{proj}/coimbatore_district_official_v2.geojson"
gdf.to_file(outpath, driver="GeoJSON")
print(f"\n  Saved validated boundary to: {outpath}")

# Also save in GPKG format
gpkg_path = f"{proj}/coimbatore_district_official_v2.gpkg"
gdf.to_file(gpkg_path, driver="GPKG", layer="coimbatore_district")
print(f"  Saved GPKG to: {gpkg_path}")
