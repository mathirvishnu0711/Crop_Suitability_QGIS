import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.mask import mask
from rasterio.transform import from_bounds
import numpy as np
import os
import sys
import json
import fiona

sys.stdout.reconfigure(encoding='utf-8')

# Paths
raw_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\temperature'
out_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\climate\temperature'
district_shp = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary\coimbatore_district_official.gpkg'
ref_raster = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\rainfall\rainfall_annual_mean.tif'

os.makedirs(out_dir, exist_ok=True)

# Phase 2 master grid parameters (from feature_alignment.json)
TARGET_CRS = 'EPSG:32643'
TARGET_SHAPE = (526, 281)  # (height, width) in rasterio convention — width=281, height=526
TARGET_BOUNDS = (680750.0, 1130250.0, 751000.0, 1261750.0)
TARGET_RES = (250.0, 250.0)

# Target transform
target_transform = from_bounds(
    TARGET_BOUNDS[0], TARGET_BOUNDS[1],
    TARGET_BOUNDS[2], TARGET_BOUNDS[3],
    TARGET_SHAPE[1], TARGET_SHAPE[0]
)

# Get Coimbatore district geometry for clipping
print('Reading district boundary...')
with fiona.open(district_shp, 'r') as src:
    district_geom = [feature['geometry'] for feature in src]
    district_crs = src.crs
print(f'  District CRS: {district_crs}')
print(f'  Features: {len(district_geom)}')

# Process all 36 files
variables = ['tavg', 'tmin', 'tmax']
months = list(range(1, 13))
month_names = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']

results = []

for var in variables:
    for m in months:
        month_str = f'{m:02d}'
        month_name = month_names[m-1]
        src_file = os.path.join(raw_dir, f'wc2.1_2.5m_{var}_{month_str}.tif')
        out_file = os.path.join(out_dir, f'temperature_{var}_{month_name}_250m.tif')
        
        if not os.path.exists(src_file):
            print(f'  SKIP: {src_file} not found')
            continue
        
        print(f'Processing {var} {month_name}...')
        
        with rasterio.open(src_file) as src:
            # Step 1: Clip to district bounding box (in EPSG:4326)
            # First transform district geom to src CRS (EPSG:4326)
            from rasterio.warp import transform_geom
            geom_4326 = transform_geom(district_crs, 'EPSG:4326', district_geom)
            
            # Get bounding box of district in EPSG:4326
            import shapely.geometry as geom
            district_poly = geom.shape(geom_4326[0])
            bbox = district_poly.bounds  # (minx, miny, maxx, maxy)
            
            # Expand bbox slightly for buffer
            buffer = 0.5  # ~55km buffer in degrees
            window = rasterio.windows.from_bounds(
                bbox[0] - buffer, bbox[1] - buffer,
                bbox[2] + buffer, bbox[3] + buffer,
                src.transform
            )
            
            # Read clipped data
            data_clipped = src.read(1, window=window)
            
            # Get the clipped transform
            clipped_transform = rasterio.windows.transform(window, src.transform)
            clipped_height, clipped_width = data_clipped.shape
        
        # Step 2: Reproject and resample to Phase 2 grid
        destination = np.zeros(TARGET_SHAPE, dtype=np.float32)
        
        reproject(
            source=data_clipped,
            destination=destination,
            src_transform=clipped_transform,
            src_crs='EPSG:4326',
            src_nodata=src.nodata,
            dst_transform=target_transform,
            dst_crs=TARGET_CRS,
            dst_nodata=-9999,
            resampling=Resampling.bilinear
        )
        
        # Set nodata
        destination[destination == -9999] = np.nan
        
        # Write output
        profile = {
            'driver': 'GTiff',
            'dtype': 'float32',
            'width': TARGET_SHAPE[1],
            'height': TARGET_SHAPE[0],
            'count': 1,
            'crs': TARGET_CRS,
            'transform': target_transform,
            'nodata': np.nan,
        }
        
        with rasterio.open(out_file, 'w', **profile) as dst:
            dst.write(destination, 1)
        
        # Stats
        valid = destination[~np.isnan(destination)]
        stats = {
            'var': var,
            'month': month_name,
            'file': os.path.basename(out_file),
            'min': float(np.min(valid)),
            'max': float(np.max(valid)),
            'mean': float(np.mean(valid)),
            'std': float(np.std(valid)),
        }
        results.append(stats)
        print(f'  {var} {month_name}: mean={stats["mean"]:.1f}C, range=[{stats["min"]:.1f}, {stats["max"]:.1f}]')

# Compute annual mean temperature
print('\nComputing annual mean temperature...')
annual_files = []
for m_idx, month_name in enumerate(month_names):
    f = os.path.join(out_dir, f'temperature_tavg_{month_name}_250m.tif')
    if os.path.exists(f):
        annual_files.append(f)

if len(annual_files) == 12:
    stack = []
    for f in annual_files:
        with rasterio.open(f) as src:
            stack.append(src.read(1))
    stack = np.array(stack)
    
    # Annual mean
    annual_mean = np.nanmean(stack, axis=0)
    
    out_file = os.path.join(out_dir, 'temperature_mean_annual_250m.tif')
    with rasterio.open(annual_files[0]) as src:
        profile = src.profile.copy()
    with rasterio.open(out_file, 'w', **profile) as dst:
        dst.write(annual_mean.astype(np.float32), 1)
    
    valid = annual_mean[~np.isnan(annual_mean)]
    print(f'  Annual mean: {np.mean(valid):.1f}C, range=[{np.min(valid):.1f}, {np.max(valid):.1f}]')

# Compute min and max climatologies
print('\nComputing min/max climatologies...')
for var in ['tmin', 'tmax']:
    var_files = []
    for month_name in month_names:
        f = os.path.join(out_dir, f'temperature_{var}_{month_name}_250m.tif')
        if os.path.exists(f):
            var_files.append(f)
    
    if len(var_files) == 12:
        stack = []
        for f in var_files:
            with rasterio.open(f) as src:
                stack.append(src.read(1))
        stack = np.array(stack)
        
        if var == 'tmin':
            climatology = np.nanmin(stack, axis=0)
            label = 'min_climatology'
        else:
            climatology = np.nanmax(stack, axis=0)
            label = 'max_climatology'
        
        out_file = os.path.join(out_dir, f'temperature_{label}_250m.tif')
        with rasterio.open(var_files[0]) as src:
            profile = src.profile.copy()
        with rasterio.open(out_file, 'w', **profile) as dst:
            dst.write(climatology.astype(np.float32), 1)
        
        valid = climatology[~np.isnan(climatology)]
        print(f'  {var} {label}: {np.mean(valid):.1f}C, range=[{np.min(valid):.1f}, {np.max(valid):.1f}]')

# Save stats
with open(os.path.join(out_dir, 'processing_stats.json'), 'w') as f:
    json.dump(results, f, indent=2)

print('\nDone.')
print(f'Output files in: {out_dir}')
