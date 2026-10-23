"""
Phase 2: Build 250m Common Analysis Grid
- Derive slope/aspect from DEM
- Resample all layers to common 250m grid
- Align CRS, extent, grid, NoData
"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
raw_dir = os.path.join(proj, "data", "raw")
interim_dir = os.path.join(proj, "data", "interim")
grid_dir = os.path.join(proj, "data", "interim", "analysis_grid_250m")
os.makedirs(grid_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.mask import mask
import geopandas as gpd

# ============================================================
# STEP 1: Define Common Grid
# ============================================================
boundary_path = os.path.join(raw_dir, "boundary", "coimbatore_district_official.gpkg")
gdf = gpd.read_file(boundary_path)
bounds = gdf.total_bounds  # [minx, miny, maxx, maxy]

# Round to 250m grid (0.00225° ≈ 250m at equator)
grid_res = 0.00225  # ~250m in degrees

# Align bounds to grid
minx = np.floor(bounds[0] / grid_res) * grid_res
miny = np.floor(bounds[1] / grid_res) * grid_res
maxx = np.ceil(bounds[2] / grid_res) * grid_res
maxy = np.ceil(bounds[3] / grid_res) * grid_res

width = int((maxx - minx) / grid_res)
height = int((maxy - miny) / grid_res)

print("=== Common Grid Definition ===")
print(f"CRS: EPSG:4326")
print(f"Resolution: {grid_res}° (~250m)")
print(f"Bounds: {minx:.6f}, {miny:.6f}, {maxx:.6f}, {maxy:.6f}")
print(f"Dimensions: {width} × {height} pixels")
print(f"Total pixels: {width * height:,}")

# Save grid definition
grid_transform = from_bounds(minx, miny, maxx, maxy, width, height)

# ============================================================
# STEP 2: Derive Slope and Aspect from DEM
# ============================================================
dem_utm_path = os.path.join(interim_dir, "terrain", "coimbatore_dem_30m_utm43n.tif")
print(f"\n=== Deriving Slope and Aspect from {dem_utm_path} ===")

with rasterio.open(dem_utm_path) as src:
    elev = src.read(1)
    transform_utm = src.transform
    cellsize_x = abs(transform_utm[0])
    cellsize_y = abs(transform_utm[4])
    
    # Calculate slope using numpy gradient
    dy, dx = np.gradient(elev, cellsize_y, cellsize_x)
    slope_rad = np.arctan(np.sqrt(dx**2 + dy**2))
    slope_deg = np.degrees(slope_rad)
    
    # Calculate aspect
    aspect_rad = np.arctan2(-dx, dy)
    aspect_deg = np.degrees(aspect_rad)
    aspect_deg = np.where(aspect_deg < 0, aspect_deg + 360, aspect_deg)
    
    # Set nodata
    nodata_val = -9999
    slope_deg[elev == src.nodata] = nodata_val if src.nodata else -9999
    aspect_deg[elev == src.nodata] = nodata_val if src.nodata else -9999
    
    # Save slope
    slope_path = os.path.join(grid_dir, "slope_utm30m.tif")
    meta = src.meta.copy()
    meta.update({'compress': 'lzw', 'nodata': nodata_val})
    with rasterio.open(slope_path, 'w', **meta) as dst:
        dst.write(slope_deg.astype(np.float32), 1)
    print(f"  Saved slope: {slope_path}")
    
    # Save aspect
    aspect_path = os.path.join(grid_dir, "aspect_utm30m.tif")
    with rasterio.open(aspect_path, 'w', **meta) as dst:
        dst.write(aspect_deg.astype(np.float32), 1)
    print(f"  Saved aspect: {aspect_path}")
    
    # Print stats
    valid_slope = slope_deg[slope_deg > nodata_val]
    valid_aspect = aspect_deg[aspect_deg > nodata_val]
    print(f"  Slope: min={valid_slope.min():.1f}°, max={valid_slope.max():.1f}°, mean={valid_slope.mean():.1f}°")
    print(f"  Aspect: min={valid_aspect.min():.1f}°, max={valid_aspect.max():.1f}°, mean={valid_aspect.mean():.1f}°")

# ============================================================
# STEP 3: Resample all layers to 250m common grid
# ============================================================
def resample_to_grid(src_path, dst_path, target_crs='EPSG:4326', target_res=grid_res, target_bounds=(minx, miny, maxx, maxy), target_size=(width, height)):
    """Resample a raster to the common grid."""
    with rasterio.open(src_path) as src:
        src_crs = src.crs
        
        dst_transform = from_bounds(target_bounds[0], target_bounds[1], target_bounds[2], target_bounds[3], target_size[0], target_size[1])
        
        dst_meta = src.meta.copy()
        dst_meta.update({
            'crs': target_crs,
            'transform': dst_transform,
            'width': target_size[0],
            'height': target_size[1],
            'compress': 'lzw'
        })
        
        with rasterio.open(dst_path, 'w', **dst_meta) as dst:
            reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_transform=src.transform,
                src_crs=src_crs,
                dst_transform=dst_transform,
                dst_crs=target_crs,
                resampling=Resampling.bilinear
            )
    
    return dst_path

# DEM from UTM to 250m geographic
print(f"\n=== Resampling DEM to 250m grid ===")
dem_geo_path = os.path.join(interim_dir, "terrain", "coimbatore_dem_30m.tif")
dem_250_path = os.path.join(grid_dir, "dem_250m.tif")
resample_to_grid(dem_geo_path, dem_250_path)
print(f"  Saved: {dem_250_path}")

# Slope from UTM to 250m geographic
print(f"\n=== Resampling Slope to 250m grid ===")
slope_250_path = os.path.join(grid_dir, "slope_250m.tif")
resample_to_grid(slope_path, slope_250_path)
print(f"  Saved: {slope_250_path}")

# Aspect from UTM to 250m geographic
print(f"\n=== Resampling Aspect to 250m grid ===")
aspect_250_path = os.path.join(grid_dir, "aspect_250m.tif")
resample_to_grid(aspect_path, aspect_250_path)
print(f"  Saved: {aspect_250_path}")

# SoilGrids layers
soil_properties = ['phh2o', 'nitrogen', 'soc', 'sand', 'silt', 'clay', 'cec', 'bdod']
print(f"\n=== Resampling SoilGrids to 250m grid ===")
for prop in soil_properties:
    src_path = os.path.join(raw_dir, "soil", f"soilgrids_{prop}_0_5cm.tif")
    dst_path = os.path.join(grid_dir, f"soil_{prop}_250m.tif")
    if os.path.exists(src_path):
        resample_to_grid(src_path, dst_path)
        print(f"  Saved: {dst_path}")
    else:
        print(f"  MISSING: {src_path}")

# CHIRPS monthly files
chirps_dir = os.path.join(proj, "data", "processed", "climate", "chirps_monthly_cropped")
chirps_out_dir = os.path.join(grid_dir, "chirps_monthly_250m")
os.makedirs(chirps_out_dir, exist_ok=True)
print(f"\n=== Resampling CHIRPS to 250m grid ===")
chirps_files = sorted([f for f in os.listdir(chirps_dir) if f.endswith('.tif')])
for chirps_file in chirps_files:
    src_path = os.path.join(chirps_dir, chirps_file)
    dst_path = os.path.join(chirps_out_dir, chirps_file.replace('.tif', '_250m.tif'))
    resample_to_grid(src_path, dst_path)
print(f"  Saved {len(chirps_files)} CHIRPS files to {chirps_out_dir}")

print("\n=== Done with resampling ===")
