"""Re-mosaic all 4 Copernicus DEM tiles and clip to district boundary"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")
out_dir = os.path.join(proj, "data", "interim", "terrain")
os.makedirs(out_dir, exist_ok=True)

import rasterio
from rasterio.merge import merge
from rasterio.mask import mask
import geopandas as gpd

# All 4 tiles
tiles = [
    os.path.join(dem_dir, "Copernicus_DSM_10_N10_00_E076_00_DEM.tif"),
    os.path.join(dem_dir, "Copernicus_DSM_10_N10_00_E077_00_DEM.tif"),
    os.path.join(dem_dir, "Copernicus_DSM_10_N11_00_E076_00_DEM.tif"),
    os.path.join(dem_dir, "Copernicus_DSM_10_N11_00_E077_00_DEM.tif"),
]

# Output files
mosaic_path = os.path.join(out_dir, "copernicus_glo30_mosaic_full.tif")
clipped_path = os.path.join(out_dir, "coimbatore_dem_30m.tif")
clipped_utm_path = os.path.join(out_dir, "coimbatore_dem_30m_utm43n.tif")

# Boundary file
boundary_path = os.path.join(proj, "data", "raw", "boundary", "coimbatore_district_official.gpkg")

print("=== Step 1: Mosaic all 4 tiles ===")
src_files = []
for tile in tiles:
    src = rasterio.open(tile)
    src_files.append(src)
    print(f"  Loaded: {os.path.basename(tile)}")
    print(f"    Bounds: {src.bounds}")

# Mosaic
mosaic, mosaic_transform = merge(src_files)
print(f"\n  Mosaic shape: {mosaic.shape}")

# Get mosaic metadata
mosaic_meta = src_files[0].meta.copy()
mosaic_meta.update({
    'driver': 'GTiff',
    'height': mosaic.shape[1],
    'width': mosaic.shape[2],
    'transform': mosaic_transform,
    'compress': 'lzw'
})

# Save mosaic
with rasterio.open(mosaic_path, 'w', **mosaic_meta) as dst:
    dst.write(mosaic)
print(f"  Saved mosaic: {mosaic_path}")

# Close source files
for src in src_files:
    src.close()

print("\n=== Step 2: Clip to district boundary ===")
# Load boundary
gdf = gpd.read_file(boundary_path)
print(f"  Boundary CRS: {gdf.crs}")

# Ensure boundary is in same CRS as DEM
if gdf.crs != src_files[0].crs:
    gdf = gdf.to_crs(src_files[0].crs)

# Get geometries for masking
geoms = [feature['geometry'] for feature in gdf.__geo_interface__['features']]

# Open mosaic and clip
with rasterio.open(mosaic_path) as src:
    out_image, out_transform = mask(src, geoms, crop=True, nodata=-9999)
    out_meta = src.meta.copy()
    out_meta.update({
        'driver': 'GTiff',
        'height': out_image.shape[1],
        'width': out_image.shape[2],
        'transform': out_transform,
        'compress': 'lzw'
    })
    
    with rasterio.open(clipped_path, 'w', **out_meta) as dst:
        dst.write(out_image)

print(f"  Saved clipped DEM: {clipped_path}")

print("\n=== Step 3: Reproject to EPSG:32643 ===")
from rasterio.warp import calculate_default_transform, reproject, Resampling

with rasterio.open(clipped_path) as src:
    src_crs = src.crs
    dst_crs = 'EPSG:32643'
    
    transform, width, height = calculate_default_transform(
        src_crs, dst_crs, src.width, src.height, *src.bounds
    )
    
    meta = src.meta.copy()
    meta.update({
        'crs': dst_crs,
        'transform': transform,
        'width': width,
        'height': height,
        'compress': 'lzw'
    })
    
    with rasterio.open(clipped_utm_path, 'w', **meta) as dst:
        for i in range(1, src.count + 1):
            reproject(
                source=rasterio.band(src, i),
                destination=rasterio.band(dst, i),
                src_transform=src.transform,
                src_crs=src_crs,
                dst_transform=transform,
                dst_crs=dst_crs,
                resampling=Resampling.nearest
            )

print(f"  Saved UTM DEM: {clipped_utm_path}")

# Print summary
print("\n=== Summary ===")
for path in [mosaic_path, clipped_path, clipped_utm_path]:
    if os.path.exists(path):
        size = os.path.getsize(path)
        with rasterio.open(path) as src:
            print(f"\n{os.path.basename(path)}:")
            print(f"  Size: {size:,} bytes")
            print(f"  Shape: {src.shape}")
            print(f"  CRS: {src.crs}")
            print(f"  Bounds: {src.bounds}")

# Validate coverage
print("\n=== Coverage Check ===")
with rasterio.open(clipped_path) as src:
    dem_bounds = src.bounds
    data = src.read(1)
    valid_pixels = np.sum(data > -9000)
    total_pixels = data.size
    print(f"DEM bounds: {dem_bounds}")
    print(f"Valid pixels: {valid_pixels:,} / {total_pixels:,} ({valid_pixels/total_pixels*100:.1f}%)")

gdf = gpd.read_file(boundary_path)
boundary_bounds = gdf.total_bounds
print(f"Boundary bounds: {boundary_bounds}")

coverage = min(dem_bounds.right, boundary_bounds[2]) - max(dem_bounds.left, boundary_bounds[0])
coverage_pct = coverage / (boundary_bounds[2] - boundary_bounds[0]) * 100
print(f"East-West coverage: {coverage_pct:.1f}%")
