"""Check DEM coverage vs district boundary"""
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"

import rasterio
import geopandas as gpd

# Load DEM
dem_path = os.path.join(proj, "data", "interim", "terrain", "coimbatore_dem_30m.tif")
with rasterio.open(dem_path) as src:
    dem_bounds = src.bounds
    print(f"DEM bounds: {dem_bounds}")
    print(f"DEM width: {src.width} px, height: {src.height} px")

# Load boundary
boundary_path = os.path.join(proj, "data", "raw", "boundary", "coimbatore_district_official.gpkg")
gdf = gpd.read_file(boundary_path)
boundary_bounds = gdf.total_bounds
print(f"\nBoundary bounds: {boundary_bounds}")
print(f"  minx={boundary_bounds[0]:.6f}, miny={boundary_bounds[1]:.6f}")
print(f"  maxx={boundary_bounds[2]:.6f}, maxy={boundary_bounds[3]:.6f}")

# Calculate coverage
dem_area = (dem_bounds.right - dem_bounds.left) * (dem_bounds.top - dem_bounds.bottom)
boundary_area = (boundary_bounds[2] - boundary_bounds[0]) * (boundary_bounds[3] - boundary_bounds[1])
coverage = dem_area / boundary_area * 100

print(f"\nCoverage: {coverage:.1f}%")
print(f"\nMissing eastern portion: {boundary_bounds[2] - dem_bounds.right:.6f}° longitude")
print(f"Need to download tile: N10E077 and N11E077")
