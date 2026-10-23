"""
Phase 2 Correction: Step 3 - Terrain Derivatives
Calculate from projected DEM in EPSG:32643
"""
import os
import sys
import numpy as np
import json
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
raw_dir = os.path.join(proj, "data", "raw")
interim_dir = os.path.join(proj, "data", "interim")
processed_dir = os.path.join(proj, "data", "processed")
grid_dir = os.path.join(processed_dir, "grid")
terrain_dir = os.path.join(processed_dir, "terrain")
os.makedirs(terrain_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from rasterio.warp import reproject, Resampling

# ============================================================
# STEP 1: Load the high-res DEM in EPSG:32643
# ============================================================
print("=== Step 1: Load DEM ===")
dem_utm_path = os.path.join(interim_dir, "terrain", "coimbatore_dem_30m_utm43n.tif")
with rasterio.open(dem_utm_path) as src:
    elev_30m = src.read(1)
    transform_30m = src.transform
    crs_30m = src.crs
    nodata_30m = src.nodata
    cellsize_x = abs(transform_30m[0])  # ~30.7m
    cellsize_y = abs(transform_30m[4])  # ~30.7m

print(f"  CRS: {crs_30m}")
print(f"  Shape: {elev_30m.shape}")
print(f"  Cell size: {cellsize_x:.2f}m × {cellsize_y:.2f}m")

# ============================================================
# STEP 2: Calculate slope in degrees (from projected DEM)
# ============================================================
print("\n=== Step 2: Calculate slope ===")

# Mask nodata
if nodata_30m is not None:
    elev_masked = np.where(elev_30m == nodata_30m, np.nan, elev_30m)
else:
    elev_masked = elev_30m.astype(np.float64)

# Calculate gradient in meters (since DEM is in EPSG:32643)
dy, dx = np.gradient(elev_masked, cellsize_y, cellsize_x)

# Slope in degrees
slope_rad = np.arctan(np.sqrt(dx**2 + dy**2))
slope_deg = np.degrees(slope_rad)

print(f"  Slope: min={np.nanmin(slope_deg):.2f}°, max={np.nanmax(slope_deg):.2f}°, mean={np.nanmean(slope_deg):.2f}°")

# ============================================================
# STEP 3: Calculate aspect in degrees
# ============================================================
print("\n=== Step 3: Calculate aspect ===")

# Aspect: 0° = North, 90° = East, 180° = South, 270° = West
aspect_rad = np.arctan2(-dx, dy)
aspect_deg = np.degrees(aspect_rad)
aspect_deg = np.where(aspect_deg < 0, aspect_deg + 360, aspect_deg)

print(f"  Aspect: min={np.nanmin(aspect_deg):.2f}°, max={np.nanmax(aspect_deg):.2f}°, mean={np.nanmean(aspect_deg):.2f}°")

# ============================================================
# STEP 4: Calculate eastness and northness
# ============================================================
print("\n=== Step 4: Calculate eastness and northness ===")

aspect_rad_for_trig = np.radians(aspect_deg)
eastness = np.sin(aspect_rad_for_trig)
northness = np.cos(aspect_rad_for_trig)

print(f"  Eastness: min={np.nanmin(eastness):.4f}, max={np.nanmax(eastness):.4f}, mean={np.nanmean(eastness):.4f}")
print(f"  Northness: min={np.nanmin(northness):.4f}, max={np.nanmax(northness):.4f}, mean={np.nanmean(northness):.4f}")

# ============================================================
# STEP 5: Save high-res terrain layers
# ============================================================
print("\n=== Step 5: Save high-res terrain layers ===")

meta_30m = {
    'driver': 'GTiff',
    'crs': crs_30m,
    'transform': transform_30m,
    'width': elev_30m.shape[1],
    'height': elev_30m.shape[0],
    'count': 1,
    'dtype': 'float32',
    'compress': 'lzw',
    'nodata': -9999
}

layers = {
    'elevation_30m': elev_masked.astype(np.float32),
    'slope_30m': slope_deg.astype(np.float32),
    'aspect_30m': aspect_deg.astype(np.float32),
    'eastness_30m': eastness.astype(np.float32),
    'northness_30m': northness.astype(np.float32),
}

for name, data in layers.items():
    outpath = os.path.join(terrain_dir, f"{name}.tif")
    with rasterio.open(outpath, 'w', **meta_30m) as dst:
        dst.write(data, 1)
    print(f"  Saved: {outpath}")

# ============================================================
# STEP 6: Aggregate to 250m grid
# ============================================================
print("\n=== Step 6: Aggregate to 250m grid ===")

# Load grid definition
grid_info_path = os.path.join(grid_dir, "grid_definition.json")
with open(grid_info_path) as f:
    grid_info = json.load(f)

target_crs = CRS.from_epsg(32643)
target_transform = rasterio.transform.from_bounds(
    grid_info['bounds']['xmin'], grid_info['bounds']['ymin'],
    grid_info['bounds']['xmax'], grid_info['bounds']['ymax'],
    grid_info['columns'], grid_info['rows']
)

def aggregate_to_grid(data_30m, transform_30m, target_shape, target_transform, method='mean'):
    """Aggregate high-res data to target grid using zonal statistics."""
    from rasterio.windows import from_bounds as window_from_bounds
    
    target_height, target_width = target_shape
    result = np.full((target_height, target_width), -9999, dtype=np.float32)
    
    for row in range(target_height):
        for col in range(target_width):
            # Get target cell bounds
            x_min = target_transform.c + col * target_transform.a
            x_max = x_min + target_transform.a
            y_max = target_transform.f + row * target_transform.e
            y_min = y_max + target_transform.e
            
            # Get window in source raster
            try:
                window = window_from_bounds(x_min, y_min, x_max, y_max, transform_30m)
                source_data = data_30m[
                    max(0, int(window.row_off)):min(data_30m.shape[0], int(window.row_off + window.height)),
                    max(0, int(window.col_off)):min(data_30m.shape[1], int(window.col_off + window.width))
                ]
                
                valid = source_data[~np.isnan(source_data) & (source_data > -9000)]
                if len(valid) > 0:
                    if method == 'mean':
                        result[row, col] = np.mean(valid)
                    elif method == 'std':
                        result[row, col] = np.std(valid) if len(valid) > 1 else 0
                    elif method == 'max':
                        result[row, col] = np.max(valid)
            except:
                pass
    
    return result

# Create output meta
meta_250m = meta_30m.copy()
meta_250m.update({
    'transform': target_transform,
    'width': grid_info['columns'],
    'height': grid_info['rows']
})

# Aggregate terrain layers
terrain_aggregations = [
    ('elevation_30m', 'elevation_mean_250m', 'mean'),
    ('elevation_30m', 'elevation_std_250m', 'std'),
    ('slope_30m', 'slope_mean_250m', 'mean'),
    ('slope_30m', 'slope_max_250m', 'max'),
    ('eastness_30m', 'eastness_mean_250m', 'mean'),
    ('northness_30m', 'northness_mean_250m', 'mean'),
]

for src_name, dst_name, method in terrain_aggregations:
    print(f"  Aggregating {src_name} -> {dst_name} ({method})")
    data_30m = layers[src_name]
    
    result = aggregate_to_grid(data_30m, transform_30m, 
                               (grid_info['rows'], grid_info['columns']),
                               target_transform, method)
    
    outpath = os.path.join(terrain_dir, f"{dst_name}.tif")
    with rasterio.open(outpath, 'w', **meta_250m) as dst:
        dst.write(result, 1)
    
    valid = result[result > -9000]
    if len(valid) > 0:
        print(f"    min={valid.min():.4f}, max={valid.max():.4f}, mean={valid.mean():.4f}")

print("\n=== Done! ===")
