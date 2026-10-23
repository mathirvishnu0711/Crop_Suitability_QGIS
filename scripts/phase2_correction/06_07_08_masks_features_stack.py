"""
Phase 2 Correction: Steps 6-8 - Masks, Feature Table, Feature Stack
"""
import os
import sys
import numpy as np
import json
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
raw_dir = os.path.join(proj, "data", "raw")
processed_dir = os.path.join(proj, "data", "processed")
grid_dir = os.path.join(processed_dir, "grid")
terrain_dir = os.path.join(processed_dir, "terrain")
soil_dir = os.path.join(processed_dir, "soil")
rainfall_dir = os.path.join(processed_dir, "rainfall")
masks_dir = os.path.join(processed_dir, "masks")
features_dir = os.path.join(processed_dir, "features")
os.makedirs(masks_dir, exist_ok=True)
os.makedirs(features_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS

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

rows = grid_info['rows']
cols = grid_info['columns']

# ============================================================
# STEP 6: Create District and Valid Feature Masks
# ============================================================
print("=" * 60)
print("STEP 6: CREATE MASKS")
print("=" * 60)

# Load district fraction
fraction_path = os.path.join(grid_dir, "district_fraction_250m.tif")
with rasterio.open(fraction_path) as src:
    district_fraction = src.read(1)

# District mask (any cell with district_fraction > 0)
district_mask = district_fraction > 0

# Valid feature mask (cells where all features are valid)
terrain_dir_path = os.path.join(terrain_dir, "elevation_mean_250m.tif")
with rasterio.open(terrain_dir_path) as src:
    elevation = src.read(1)
    valid_terrain = elevation > -9000

# Soil mask
soil_ph_path = os.path.join(soil_dir, "soil_ph_250m.tif")
with rasterio.open(soil_ph_path) as src:
    soil_ph = src.read(1)
    valid_soil = soil_ph > -9000

# Rainfall mask
rainfall_path = os.path.join(rainfall_dir, "rainfall_annual_mean_250m.tif")
with rasterio.open(rainfall_path) as src:
    rainfall = src.read(1)
    valid_rainfall = rainfall > -9000

# Combined valid feature mask
valid_feature = valid_terrain & valid_soil & valid_rainfall

# Save masks
meta_mask = {
    'driver': 'GTiff',
    'crs': target_crs,
    'transform': target_transform,
    'width': cols,
    'height': rows,
    'count': 1,
    'dtype': 'uint8',
    'compress': 'lzw',
    'nodata': 255
}

# District mask
district_mask_path = os.path.join(masks_dir, "district_mask_250m.tif")
with rasterio.open(district_mask_path, 'w', **meta_mask) as dst:
    dst.write(district_mask.astype(np.uint8), 1)

# Valid feature mask
valid_mask_path = os.path.join(masks_dir, "valid_feature_mask_250m.tif")
with rasterio.open(valid_mask_path, 'w', **meta_mask) as dst:
    dst.write(valid_feature.astype(np.uint8), 1)

# Mask statistics
total_cells = rows * cols
district_cells = district_mask.sum()
fully_inside = (district_fraction == 1.0).sum()
edge_cells = district_mask.sum() - fully_inside
valid_feature_cells = valid_feature.sum()
incomplete = district_cells - valid_feature_cells

print(f"  Total raster cells: {total_cells:,}")
print(f"  Cells intersecting district: {district_cells:,}")
print(f"  Fully inside cells: {fully_inside:,}")
print(f"  Edge cells: {edge_cells:,}")
print(f"  Fully valid feature cells: {valid_feature_cells:,}")
print(f"  Incomplete cells: {incomplete:,}")
print(f"  Usable percentage: {valid_feature_cells/district_cells*100:.1f}%")

# ============================================================
# STEP 7: Build Spatial Feature Table
# ============================================================
print("\n" + "=" * 60)
print("STEP 7: BUILD FEATURE TABLE")
print("=" * 60)

# Create coordinate grids
x_coords = np.arange(cols) * 250 + grid_info['origin_x'] + 125  # center
y_coords = grid_info['origin_y'] - np.arange(rows) * 250 - 125  # center

xx, yy = np.meshgrid(x_coords, y_coords)

# Convert to geographic coordinates
from rasterio.transform import xy
geo_coords = [xy(target_transform, r, c, offset='center') 
              for r in range(rows) for c in range(cols)]
lon_arr = np.array([g[0] for g in geo_coords]).reshape(rows, cols)
lat_arr = np.array([g[1] for g in geo_coords]).reshape(rows, cols)

# Load all feature layers
print("  Loading feature layers...")

# Terrain
elevation_mean = rasterio.open(os.path.join(terrain_dir, "elevation_mean_250m.tif")).read(1)
elevation_std = rasterio.open(os.path.join(terrain_dir, "elevation_std_250m.tif")).read(1)
slope_mean = rasterio.open(os.path.join(terrain_dir, "slope_mean_250m.tif")).read(1)
slope_max = rasterio.open(os.path.join(terrain_dir, "slope_max_250m.tif")).read(1)
eastness_mean = rasterio.open(os.path.join(terrain_dir, "eastness_mean_250m.tif")).read(1)
northness_mean = rasterio.open(os.path.join(terrain_dir, "northness_mean_250m.tif")).read(1)

# Soil
soil_ph = rasterio.open(os.path.join(soil_dir, "soil_ph_250m.tif")).read(1)
soil_nitrogen = rasterio.open(os.path.join(soil_dir, "soil_nitrogen_250m.tif")).read(1)
soil_soc = rasterio.open(os.path.join(soil_dir, "soil_soc_250m.tif")).read(1)
soil_sand = rasterio.open(os.path.join(soil_dir, "soil_sand_250m.tif")).read(1)
soil_silt = rasterio.open(os.path.join(soil_dir, "soil_silt_250m.tif")).read(1)
soil_clay = rasterio.open(os.path.join(soil_dir, "soil_clay_250m.tif")).read(1)
soil_cec = rasterio.open(os.path.join(soil_dir, "soil_cec_250m.tif")).read(1)
soil_bd = rasterio.open(os.path.join(soil_dir, "soil_bulk_density_250m.tif")).read(1)

# Rainfall monthly means
month_names = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
               'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
rainfall_monthly = {}
for m_name in month_names:
    rainfall_monthly[m_name] = rasterio.open(
        os.path.join(rainfall_dir, f"rainfall_mean_{m_name}_250m.tif")
    ).read(1)

# Rainfall summaries
rainfall_annual_mean = rasterio.open(os.path.join(rainfall_dir, "rainfall_annual_mean_250m.tif")).read(1)
rainfall_annual_std = rasterio.open(os.path.join(rainfall_dir, "rainfall_annual_std_250m.tif")).read(1)
rainfall_annual_cv = rasterio.open(os.path.join(rainfall_dir, "rainfall_annual_cv_250m.tif")).read(1)
rainfall_jun_sep = rasterio.open(os.path.join(rainfall_dir, "rainfall_jun_sep_avg_250m.tif")).read(1)
rainfall_oct_dec = rasterio.open(os.path.join(rainfall_dir, "rainfall_oct_dec_avg_250m.tif")).read(1)

print("  Building feature table...")

# Create masks for each feature type
valid_terrain = elevation_mean > -9000
valid_soil = soil_ph > -9000
valid_rainfall = rainfall_annual_mean > -9000
feature_complete = valid_terrain & valid_soil & valid_rainfall

# Build DataFrame for district cells
feature_rows = []
for row_idx in range(rows):
    for col_idx in range(cols):
        if district_fraction[row_idx, col_idx] > 0:
            cell_id = row_idx * cols + col_idx
            
            feature_rows.append({
                'cell_id': cell_id,
                'x_utm': xx[row_idx, col_idx],
                'y_utm': yy[row_idx, col_idx],
                'longitude': lon_arr[row_idx, col_idx],
                'latitude': lat_arr[row_idx, col_idx],
                'district_fraction': district_fraction[row_idx, col_idx],
                
                # Terrain
                'elevation_mean': elevation_mean[row_idx, col_idx],
                'elevation_std': elevation_std[row_idx, col_idx],
                'slope_mean': slope_mean[row_idx, col_idx],
                'slope_max': slope_max[row_idx, col_idx],
                'eastness_mean': eastness_mean[row_idx, col_idx],
                'northness_mean': northness_mean[row_idx, col_idx],
                
                # Soil
                'soil_ph': soil_ph[row_idx, col_idx],
                'soil_nitrogen': soil_nitrogen[row_idx, col_idx],
                'soil_soc': soil_soc[row_idx, col_idx],
                'soil_sand': soil_sand[row_idx, col_idx],
                'soil_silt': soil_silt[row_idx, col_idx],
                'soil_clay': soil_clay[row_idx, col_idx],
                'soil_cec': soil_cec[row_idx, col_idx],
                'soil_bulk_density': soil_bd[row_idx, col_idx],
                
                # Rainfall monthly
                **{f'rainfall_mean_{m}': rainfall_monthly[m][row_idx, col_idx] for m in month_names},
                
                # Rainfall summaries
                'rainfall_annual_mean': rainfall_annual_mean[row_idx, col_idx],
                'rainfall_annual_std': rainfall_annual_std[row_idx, col_idx],
                'rainfall_annual_cv': rainfall_annual_cv[row_idx, col_idx],
                'rainfall_jun_sep': rainfall_jun_sep[row_idx, col_idx],
                'rainfall_oct_dec': rainfall_oct_dec[row_idx, col_idx],
                
                # Validity flags
                'valid_soil': bool(valid_soil[row_idx, col_idx]),
                'valid_terrain': bool(valid_terrain[row_idx, col_idx]),
                'valid_rainfall': bool(valid_rainfall[row_idx, col_idx]),
                'feature_complete': bool(feature_complete[row_idx, col_idx])
            })

df = pd.DataFrame(feature_rows)

# Save as parquet
parquet_path = os.path.join(features_dir, "spatial_features_250m.parquet")
df.to_parquet(parquet_path, index=False)
print(f"  Saved parquet: {parquet_path}")

# Save preview CSV
csv_path = os.path.join(features_dir, "spatial_features_250m_preview.csv")
df.head(100).to_csv(csv_path, index=False)
print(f"  Saved CSV preview: {csv_path}")

print(f"  Total rows: {len(df):,}")
print(f"  Columns: {len(df.columns)}")
print(f"  Feature complete: {df['feature_complete'].sum():,} / {len(df):,}")

# ============================================================
# STEP 8: Build Multiband Feature Stack
# ============================================================
print("\n" + "=" * 60)
print("STEP 8: BUILD FEATURE STACK")
print("=" * 60)

# Define bands
bands = [
    ('elevation_mean', terrain_dir, 'elevation_mean_250m.tif', 'Copernicus GLO-30 DEM', '~30m', 'meters', 'mean aggregation'),
    ('elevation_std', terrain_dir, 'elevation_std_250m.tif', 'Copernicus GLO-30 DEM', '~30m', 'meters', 'std aggregation'),
    ('slope_mean', terrain_dir, 'slope_mean_250m.tif', 'Copernicus GLO-30 DEM', '~30m', 'degrees', 'mean aggregation'),
    ('slope_max', terrain_dir, 'slope_max_250m.tif', 'Copernicus GLO-30 DEM', '~30m', 'degrees', 'max aggregation'),
    ('eastness_mean', terrain_dir, 'eastness_mean_250m.tif', 'Copernicus GLO-30 DEM', '~30m', 'unitless', 'sin(aspect) mean'),
    ('northness_mean', terrain_dir, 'northness_mean_250m.tif', 'Copernicus GLO-30 DEM', '~30m', 'unitless', 'cos(aspect) mean'),
    ('soil_ph', soil_dir, 'soil_ph_250m.tif', 'ISRIC SoilGrids', '~250m', 'pH', '×0.1 scaling'),
    ('soil_nitrogen', soil_dir, 'soil_nitrogen_250m.tif', 'ISRIC SoilGrids', '~250m', 'g/kg', '×0.01 scaling'),
    ('soil_soc', soil_dir, 'soil_soc_250m.tif', 'ISRIC SoilGrids', '~250m', 'g/kg', '×0.1 scaling'),
    ('soil_sand', soil_dir, 'soil_sand_250m.tif', 'ISRIC SoilGrids', '~250m', '%', '×0.1 scaling'),
    ('soil_silt', soil_dir, 'soil_silt_250m.tif', 'ISRIC SoilGrids', '~250m', '%', '×0.1 scaling'),
    ('soil_clay', soil_dir, 'soil_clay_250m.tif', 'ISRIC SoilGrids', '~250m', '%', '×0.1 scaling'),
    ('soil_cec', soil_dir, 'soil_cec_250m.tif', 'ISRIC SoilGrids', '~250m', 'cmol/kg', '×0.1 scaling'),
    ('soil_bulk_density', soil_dir, 'soil_bulk_density_250m.tif', 'ISRIC SoilGrids', '~250m', 'g/cm³', '×0.01 scaling'),
]

# Add monthly rainfall bands
for m_name in month_names:
    bands.append((
        f'rainfall_mean_{m_name}',
        rainfall_dir,
        f'rainfall_mean_{m_name}_250m.tif',
        'CHIRPS v2.0',
        '~5.5km (native)',
        'mm/month',
        'climatology mean'
    ))

# Add rainfall summary bands
bands.extend([
    ('rainfall_annual_mean', rainfall_dir, 'rainfall_annual_mean_250m.tif', 'CHIRPS v2.0', '~5.5km (native)', 'mm/year', '10-year mean'),
    ('rainfall_annual_std', rainfall_dir, 'rainfall_annual_std_250m.tif', 'CHIRPS v2.0', '~5.5km (native)', 'mm/year', '10-year std'),
    ('rainfall_annual_cv', rainfall_dir, 'rainfall_annual_cv_250m.tif', 'CHIRPS v2.0', '~5.5km (native)', '%', 'CV = std/mean×100'),
    ('rainfall_jun_sep', rainfall_dir, 'rainfall_jun_sep_avg_250m.tif', 'CHIRPS v2.0', '~5.5km (native)', 'mm', 'Kharif sum mean'),
    ('rainfall_oct_dec', rainfall_dir, 'rainfall_oct_dec_avg_250m.tif', 'CHIRPS v2.0', '~5.5km (native)', 'mm', 'Rabi sum mean'),
])

# Create multiband stack
stack_path = os.path.join(features_dir, "spatial_feature_stack_250m.tif")

meta_stack = {
    'driver': 'GTiff',
    'crs': target_crs,
    'transform': target_transform,
    'width': cols,
    'height': rows,
    'count': len(bands),
    'dtype': 'float32',
    'compress': 'lzw',
    'nodata': -9999
}

with rasterio.open(stack_path, 'w', **meta_stack) as dst:
    for i, (name, src_dir, filename, source, native_res, units, method) in enumerate(bands, 1):
        src_path = os.path.join(src_dir, filename)
        with rasterio.open(src_path) as src:
            data = src.read(1)
        dst.write(data.astype(np.float32), i)
        print(f"  Band {i:2d}: {name}")

print(f"\n  Saved: {stack_path}")
print(f"  Bands: {len(bands)}")

# Save metadata
metadata = {
    'grid': {
        'crs': 'EPSG:32643',
        'pixel_size_m': 250,
        'rows': rows,
        'columns': cols,
        'bounds': grid_info['bounds']
    },
    'bands': []
}

for i, (name, src_dir, filename, source, native_res, units, method) in enumerate(bands, 1):
    metadata['bands'].append({
        'band_number': i,
        'feature_name': name,
        'source': source,
        'native_source_resolution': native_res,
        'analysis_resolution': '250m',
        'units': units,
        'processing_method': method,
        'resampling_method': 'bilinear' if 'rainfall' in name else 'bilinear'
    })

metadata_path = os.path.join(features_dir, "feature_stack_metadata.json")
with open(metadata_path, 'w') as f:
    json.dump(metadata, f, indent=2)
print(f"  Saved metadata: {metadata_path}")

print("\n=== Done! ===")
