"""
Phase 2 Correction: Step 1 - Create Master Analysis Grid (Optimized)
EPSG:32643, exactly 250m × 250m pixel size
"""
import os
import sys
import numpy as np
import json
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
raw_dir = os.path.join(proj, "data", "raw")
processed_dir = os.path.join(proj, "data", "processed")
grid_dir = os.path.join(processed_dir, "grid")
os.makedirs(grid_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from rasterio.features import rasterize
import geopandas as gpd
from shapely.geometry import box
from shapely.prepared import prep

# ============================================================
# STEP 1: Load and project boundary to EPSG:32643
# ============================================================
print("=== Step 1: Load and project boundary ===")
boundary_path = os.path.join(raw_dir, "boundary", "coimbatore_district_official.gpkg")
gdf = gpd.read_file(boundary_path)
gdf_utm = gdf.to_crs('EPSG:32643')
bounds_utm = gdf_utm.total_bounds
print(f"  UTM Bounds: {bounds_utm}")

# ============================================================
# STEP 2: Create exact 250m grid
# ============================================================
print("\n=== Step 2: Create 250m grid ===")
pixel_size = 250.0

minx = np.floor(bounds_utm[0] / pixel_size) * pixel_size
miny = np.floor(bounds_utm[1] / pixel_size) * pixel_size
maxx = np.ceil(bounds_utm[2] / pixel_size) * pixel_size
maxy = np.ceil(bounds_utm[3] / pixel_size) * pixel_size

width = int((maxx - minx) / pixel_size)
height = int((maxy - miny) / pixel_size)

transform = from_bounds(minx, miny, maxx, maxy, width, height)

print(f"  Pixel size: {pixel_size}m × {pixel_size}m")
print(f"  Origin (top-left): ({minx}, {maxy})")
print(f"  Bounds: xmin={minx}, ymin={miny}, xmax={maxx}, ymax={maxy}")
print(f"  Dimensions: {width} × {height} pixels")
print(f"  Total pixels: {width * height:,}")

# ============================================================
# STEP 3: Create template raster
# ============================================================
print("\n=== Step 3: Create template raster ===")
template_path = os.path.join(grid_dir, "analysis_grid_template_250m.tif")

meta = {
    'driver': 'GTiff',
    'crs': CRS.from_epsg(32643),
    'transform': transform,
    'width': width,
    'height': height,
    'count': 1,
    'dtype': 'float32',
    'compress': 'lzw',
    'nodata': -9999
}

with rasterio.open(template_path, 'w', **meta) as dst:
    dst.write(np.full((1, height, width), -9999, dtype=np.float32))

print(f"  Saved: {template_path}")

# ============================================================
# STEP 4: Create district fraction raster
# ============================================================
print("\n=== Step 4: Create district fraction raster ===")

# Rasterize district boundary to calculate cell fractions
district_geom = gdf_utm.geometry.iloc[0]
shapes = [(district_geom, 1)]

# Create district mask
district_mask = rasterize(
    shapes,
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype=np.float32
)

# For fractional cells, calculate exact fraction
prepared_district = prep(district_geom)
print("  Calculating district fractions for edge cells...")

# Create fraction raster
fraction_data = np.zeros((height, width), dtype=np.float32)
edge_count = 0
inside_count = 0

for row in range(height):
    for col in range(width):
        # Calculate cell bounds
        x_min = minx + col * pixel_size
        x_max = x_min + pixel_size
        y_max = maxy - row * pixel_size
        y_min = y_max - pixel_size
        
        cell_area = pixel_size * pixel_size
        
        # Check if cell intersects district
        cell_box = box(x_min, y_min, x_max, y_max)
        
        if district_mask[row, col] == 1:
            # Cell center is inside district - check if it's fully inside
            if prepared_district.contains(cell_box):
                fraction_data[row, col] = 1.0
                inside_count += 1
            else:
                # Edge cell - calculate fraction
                intersection = cell_box.intersection(district_geom)
                fraction_data[row, col] = intersection.area / cell_area
                edge_count += 1

print(f"  Fully inside cells: {inside_count:,}")
print(f"  Edge cells: {edge_count:,}")

# Save district fraction
fraction_path = os.path.join(grid_dir, "district_fraction_250m.tif")
with rasterio.open(fraction_path, 'w', **meta) as dst:
    dst.write(fraction_data, 1)

print(f"  Saved: {fraction_path}")

# ============================================================
# STEP 5: Create vector grid (batch optimized)
# ============================================================
print("\n=== Step 5: Create vector grid ===")

# Create grid coordinates efficiently
cols_arr, rows_arr = np.meshgrid(np.arange(width), np.arange(height))
cols_flat = cols_arr.flatten()
rows_flat = rows_arr.flatten()

# Calculate UTM coordinates
x_utm = minx + (cols_flat + 0.5) * pixel_size
y_utm = maxy - (rows_flat + 0.5) * pixel_size
cell_ids = np.arange(len(cols_flat))
areas = np.full(len(cols_flat), pixel_size * pixel_size)

# Convert centers to geographic coordinates using transform
from rasterio.transform import xy
geo_coords = [xy(transform, r, c, offset='center') for r, c in zip(rows_flat, cols_flat)]
lon_arr = np.array([g[0] for g in geo_coords])
lat_arr = np.array([g[1] for g in geo_coords])

# Get district fraction values
fraction_flat = fraction_data.flatten()

# Build DataFrame
grid_df = gpd.GeoDataFrame({
    'cell_id': cell_ids,
    'row': rows_flat,
    'col': cols_flat,
    'x_utm': x_utm,
    'y_utm': y_utm,
    'longitude': lon_arr,
    'latitude': lat_arr,
    'area_m2': areas,
    'district_fraction': fraction_flat
}, geometry=gpd.points_from_xy(x_utm, y_utm), crs='EPSG:32643')

# Filter to only cells that intersect district
grid_district = grid_df[grid_df['district_fraction'] > 0].copy()
print(f"  Total grid cells: {len(grid_df):,}")
print(f"  District cells: {len(grid_district):,}")

# Save vector grid
grid_vector_path = os.path.join(grid_dir, "analysis_grid_250m.gpkg")
grid_district.to_file(grid_vector_path, driver='GPKG')
print(f"  Saved: {grid_vector_path}")

# ============================================================
# STEP 6: Document grid properties
# ============================================================
print("\n=== Step 6: Document grid properties ===")
grid_info = {
    'crs': 'EPSG:32643',
    'crs_name': 'WGS 84 / UTM Zone 43N',
    'pixel_width_m': pixel_size,
    'pixel_height_m': pixel_size,
    'origin_x': float(minx),
    'origin_y': float(maxy),
    'bounds': {
        'xmin': float(minx),
        'ymin': float(miny),
        'xmax': float(maxx),
        'ymax': float(maxy)
    },
    'rows': height,
    'columns': width,
    'total_pixels': width * height,
    'affine_transform': [float(transform.a), float(transform.b), float(transform.c),
                         float(transform.d), float(transform.e), float(transform.f)],
    'district_cells': int(grid_district.shape[0]),
    'fully_inside_cells': int(inside_count),
    'edge_cells': int(edge_count)
}

info_path = os.path.join(grid_dir, "grid_definition.json")
with open(info_path, 'w') as f:
    json.dump(grid_info, f, indent=2)
print(f"  Saved: {info_path}")

print("\n=== Grid Definition Summary ===")
for key, value in grid_info.items():
    print(f"  {key}: {value}")

print("\n=== Done! ===")
