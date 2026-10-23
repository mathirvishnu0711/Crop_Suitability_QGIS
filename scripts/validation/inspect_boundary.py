"""Inspect boundary files to determine if district polygon is complete"""
import json
import geopandas as gpd
from pathlib import Path
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
bdir = proj / "data" / "raw" / "boundary"

# Check all GeoJSON files
for f in sorted(bdir.glob("*.geojson")):
    with open(f) as fh:
        data = json.load(fh)
    geom_type = data.get("type", "unknown")
    n_features = len(data.get("features", []))
    print(f"=== {f.name} ===")
    print(f"  Type: {geom_type}")
    print(f"  Features: {n_features}")
    if data.get("features"):
        props = data["features"][0].get("properties", {})
        print(f"  Properties keys: {list(props.keys())}")
        for k, v in props.items():
            print(f"    {k}: {v}")
        g = data["features"][0].get("geometry", {})
        print(f"  Geometry type: {g.get('type', 'unknown')}")
    print()

# Check GPKG
gpkg = bdir / "coimbatore_district_official.gpkg"
if gpkg.exists():
    import fiona
    layers = fiona.listlayers(str(gpkg))
    print(f"=== GPKG layers: {layers} ===")
    for layer in layers:
        gdf = gpd.read_file(gpkg, layer=layer)
        print(f"  {layer}: {len(gdf)} features")
        print(f"    Columns: {list(gdf.columns)}")
        if len(gdf) > 0:
            print(f"    CRS: {gdf.crs}")
    print()

# Calculate area of the official boundary in UTM 43N
print("=== AREA CALCULATION ===")
gdf = gpd.read_file(bdir / "coimbatore_district_official.geojson")
print(f"  Input CRS: {gdf.crs}")
print(f"  Features: {len(gdf)}")

# Project to UTM 43N for area calculation
gdf_utm = gdf.to_crs(epsg=32643)
area_sqm = gdf_utm.geometry.area.sum()
area_sqkm = area_sqm / 1e6
print(f"  Area (EPSG:32643): {area_sqm:,.0f} sq m = {area_sqkm:,.1f} sq km")

# Check if it's a single polygon or multiple
for i, row in gdf.iterrows():
    geom = row.geometry
    print(f"  Feature {i}: type={geom.geom_type}")
    if hasattr(geom, 'geoms'):
        print(f"    Multi-part: {len(list(geom.geoms))} parts")

# Also check the smaller boundary file
print("\n=== SMALLER BOUNDARY ===")
gdf2 = gpd.read_file(bdir / "coimbatore_district_boundary.geojson")
print(f"  CRS: {gdf2.crs}")
print(f"  Features: {len(gdf2)}")
gdf2_utm = gdf2.to_crs(epsg=32643)
area2 = gdf2_utm.geometry.area.sum() / 1e6
print(f"  Area (EPSG:32643): {area2:,.1f} sq km")
for k, v in gdf2.iloc[0].drop("geometry").items():
    print(f"    {k}: {v}")
