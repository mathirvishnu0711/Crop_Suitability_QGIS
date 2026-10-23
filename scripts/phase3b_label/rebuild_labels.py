"""Rebuild confidence and fraction layers with correct WorldCereal interpretation"""
import rasterio
from rasterio.windows import from_bounds
from rasterio.transform import xy
from rasterio.warp import transform_bounds
import numpy as np
import json
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
wc_dir = f'{proj}/data/raw/crop_labels/worldcereal'
grid_path = f'{proj}/data/processed/grid/analysis_grid_template_250m.tif'
mask_path = f'{proj}/data/processed/masks/district_mask_250m.tif'

# Load master grid info
with rasterio.open(grid_path) as grid_src:
    grid_transform = grid_src.transform
    grid_crs = grid_src.crs
    grid_shape = (grid_src.height, grid_src.width)
    grid_bounds = grid_src.bounds
    print(f'Master grid: {grid_shape[0]}x{grid_shape[1]}, CRS={grid_crs}')
    print(f'Grid bounds: {grid_bounds}')
    
    # Get the exact affine transform for comparison
    print(f'Grid transform: {grid_transform}')

# Load district mask
with rasterio.open(mask_path) as mask_src:
    district_mask = mask_src.read(1)
    print(f'District cells: {np.sum(district_mask==1)}')

from pyproj import Transformer

def aggregate_correct(source_path, district_mask, grid_transform, grid_shape, grid_crs, 
                      output_dir, output_name):
    """
    Correctly aggregate WorldCereal to 250m with proper band interpretation.
    
    Maize raster:
      Band 1 (CLASSIFICATION): 0=no_data, 100=maize, 254=non_maize
      Band 2 (CONFIDENCE): 1-99 for all classified pixels, 254=non_maize
    
    For maize fraction: count(Band1==100) / total_valid_pixels
    For maize confidence: Band2 value ONLY where Band1==100
    """
    print(f'\n{"="*70}')
    print(f'Aggregating: {os.path.basename(source_path)}')
    print(f'{"="*70}')
    
    with rasterio.open(source_path) as src:
        print(f'Source: {src.width}x{src.height}, CRS={src.crs}, bands={src.count}')
        print(f'Source bounds: {src.bounds}')
        
        transformer = Transformer.from_crs(str(grid_crs), str(src.crs), always_xy=True)
        
        # Output arrays
        maize_frac = np.full(grid_shape, np.nan, dtype=np.float32)
        maize_conf_mean = np.full(grid_shape, np.nan, dtype=np.float32)
        maize_conf_median = np.full(grid_shape, np.nan, dtype=np.float32)
        valid_source_frac = np.full(grid_shape, np.nan, dtype=np.float32)
        
        total_cells = grid_shape[0] * grid_shape[1]
        processed = 0
        success = 0
        
        for row in range(grid_shape[0]):
            for col in range(grid_shape[1]):
                processed += 1
                if processed % 25000 == 0:
                    print(f'  {processed}/{total_cells} ({100*processed/total_cells:.1f}%) success={success}')
                
                # Grid cell bounds in EPSG:32643
                x_min_32643, y_max_32643 = xy(grid_transform, row, col)
                x_max_32643, y_min_32643 = xy(grid_transform, row + 1, col + 1)
                
                # Transform to EPSG:4326
                x_min, y_min = transformer.transform(x_min_32643, y_min_32643)
                x_max, y_max = transformer.transform(x_max_32643, y_max_32643)
                if x_min > x_max: x_min, x_max = x_max, x_min
                if y_min > y_max: y_min, y_max = y_max, y_min
                
                # Check intersection
                sb = src.bounds
                if x_max < sb.left or x_min > sb.right or y_max < sb.bottom or y_min > sb.top:
                    continue
                
                try:
                    window = from_bounds(x_min, y_min, x_max, y_max, src.transform)
                    if window.width * window.height > 500000:
                        continue
                    
                    cls = src.read(1, window=window)  # Classification band
                    conf = src.read(2, window=window)  # Confidence band
                    
                    # Valid pixels: not nodata (255)
                    valid_mask = (cls != 255) & (conf != 255)
                    total_valid = valid_mask.sum()
                    
                    if total_valid == 0:
                        continue
                    
                    valid_source_frac[row, col] = total_valid / cls.size
                    
                    # Maize fraction: pixels where cls==100 / total valid
                    maize_mask = (cls == 100) & valid_mask
                    maize_count = maize_mask.sum()
                    maize_frac[row, col] = maize_count / total_valid
                    
                    # Maize confidence: ONLY where cls==100 (actual maize pixels)
                    if maize_count > 0:
                        # Get confidence values for maize pixels only
                        maize_conf_values = conf[maize_mask].astype(float)
                        # Filter out 254 (shouldn't appear for maize pixels, but be safe)
                        maize_conf_values = maize_conf_values[maize_conf_values < 254]
                        
                        if len(maize_conf_values) > 0:
                            maize_conf_mean[row, col] = np.mean(maize_conf_values)
                            maize_conf_median[row, col] = np.median(maize_conf_values)
                    
                    success += 1
                except:
                    continue
        
        print(f'  Done: success={success}')
        
        # Save outputs
        os.makedirs(output_dir, exist_ok=True)
        
        for arr, name in [(maize_frac, 'maize_fraction'), 
                          (valid_source_frac, 'valid_source_fraction'),
                          (maize_conf_mean, 'maize_confidence_mean'),
                          (maize_conf_median, 'maize_confidence_median')]:
            out_path = os.path.join(output_dir, f'{name}_250m.tif')
            with rasterio.open(grid_path) as grid_src:
                profile = grid_src.profile.copy()
                profile.update(dtype='float32', count=1, nodata=np.nan)
                with rasterio.open(out_path, 'w', **profile) as dst:
                    dst.write(arr, 1)
            print(f'  Saved: {out_path}')
        
        return maize_frac, maize_conf_mean, maize_conf_median, valid_source_frac

# ============================================================
# Rebuild maize fraction and confidence
# ============================================================
maize_path = os.path.join(wc_dir, 'worldcereal_2021_maize_coimbatore.tif')
maize_dir = f'{proj}/data/processed/labels/maize'

maize_frac, maize_conf_mean, maize_conf_median, maize_valid = aggregate_correct(
    maize_path, district_mask, grid_transform, grid_shape, grid_crs,
    maize_dir, 'maize'
)

# ============================================================
# Rebuild temporary crop fraction (Band 1: 0=no, 100=temp_crop)
# ============================================================
print(f'\n{"="*70}')
print(f'Aggregating: temporary crops')
print(f'{"="*70}')

temp_path = os.path.join(wc_dir, 'worldcereal_2021_temporary_crops_coimbatore.tif')
with rasterio.open(temp_path) as src:
    print(f'Source: {src.width}x{src.height}, bands={src.count}')
    
    transformer = Transformer.from_crs(str(grid_crs), str(src.crs), always_xy=True)
    temp_frac = np.full(grid_shape, np.nan, dtype=np.float32)
    temp_valid = np.full(grid_shape, np.nan, dtype=np.float32)
    
    total_cells = grid_shape[0] * grid_shape[1]
    processed = 0
    success = 0
    
    for row in range(grid_shape[0]):
        for col in range(grid_shape[1]):
            processed += 1
            if processed % 25000 == 0:
                print(f'  {processed}/{total_cells} ({100*processed/total_cells:.1f}%) success={success}')
            
            x_min_32643, y_max_32643 = xy(grid_transform, row, col)
            x_max_32643, y_min_32643 = xy(grid_transform, row + 1, col + 1)
            x_min, y_min = transformer.transform(x_min_32643, y_min_32643)
            x_max, y_max = transformer.transform(x_max_32643, y_max_32643)
            if x_min > x_max: x_min, x_max = x_max, x_min
            if y_min > y_max: y_min, y_max = y_max, y_min
            
            sb = src.bounds
            if x_max < sb.left or x_min > sb.right or y_max < sb.bottom or y_min > sb.top:
                continue
            
            try:
                window = from_bounds(x_min, y_min, x_max, y_max, src.transform)
                if window.width * window.height > 500000:
                    continue
                
                cls = src.read(1, window=window)
                valid_mask = (cls != 255)
                total_valid = valid_mask.sum()
                
                if total_valid == 0:
                    continue
                
                temp_valid[row, col] = total_valid / cls.size
                temp_mask = (cls == 100) & valid_mask
                temp_frac[row, col] = temp_mask.sum() / total_valid
                success += 1
            except:
                continue
    
    print(f'  Done: success={success}')
    
    mask_dir = f'{proj}/data/processed/labels/masks'
    for arr, name in [(temp_frac, 'temporary_crop_fraction'), (temp_valid, 'temporary_crop_valid_source_fraction')]:
        out_path = os.path.join(mask_dir, f'{name}_250m.tif')
        with rasterio.open(grid_path) as grid_src:
            profile = grid_src.profile.copy()
            profile.update(dtype='float32', count=1, nodata=np.nan)
            with rasterio.open(out_path, 'w', **profile) as dst:
                dst.write(arr, 1)
        print(f'  Saved: {out_path}')

# ============================================================
# Rebuild active cropland fraction (Band 1: 0=no, 100=active, 254=non_active)
# ============================================================
print(f'\n{"="*70}')
print(f'Aggregating: active cropland')
print(f'{"="*70}')

active_path = os.path.join(wc_dir, 'worldcereal_2021_active_cropland_coimbatore.tif')
with rasterio.open(active_path) as src:
    print(f'Source: {src.width}x{src.height}, bands={src.count}')
    
    transformer = Transformer.from_crs(str(grid_crs), str(src.crs), always_xy=True)
    active_frac = np.full(grid_shape, np.nan, dtype=np.float32)
    active_valid = np.full(grid_shape, np.nan, dtype=np.float32)
    
    processed = 0
    success = 0
    
    for row in range(grid_shape[0]):
        for col in range(grid_shape[1]):
            processed += 1
            if processed % 25000 == 0:
                print(f'  {processed}/{total_cells} ({100*processed/total_cells:.1f}%) success={success}')
            
            x_min_32643, y_max_32643 = xy(grid_transform, row, col)
            x_max_32643, y_min_32643 = xy(grid_transform, row + 1, col + 1)
            x_min, y_min = transformer.transform(x_min_32643, y_min_32643)
            x_max, y_max = transformer.transform(x_max_32643, y_max_32643)
            if x_min > x_max: x_min, x_max = x_max, x_min
            if y_min > y_max: y_min, y_max = y_max, y_min
            
            sb = src.bounds
            if x_max < sb.left or x_min > sb.right or y_max < sb.bottom or y_min > sb.top:
                continue
            
            try:
                window = from_bounds(x_min, y_min, x_max, y_max, src.transform)
                if window.width * window.height > 500000:
                    continue
                
                cls = src.read(1, window=window)
                valid_mask = (cls != 255)
                total_valid = valid_mask.sum()
                
                if total_valid == 0:
                    continue
                
                active_valid[row, col] = total_valid / cls.size
                active_mask = (cls == 100) & valid_mask
                active_frac[row, col] = active_mask.sum() / total_valid
                success += 1
            except:
                continue
    
    print(f'  Done: success={success}')
    
    mask_dir = f'{proj}/data/processed/labels/masks'
    for arr, name in [(active_frac, 'active_cropland_fraction'), (active_valid, 'active_cropland_valid_source_fraction')]:
        out_path = os.path.join(mask_dir, f'{name}_250m.tif')
        with rasterio.open(grid_path) as grid_src:
            profile = grid_src.profile.copy()
            profile.update(dtype='float32', count=1, nodata=np.nan)
            with rasterio.open(out_path, 'w', **profile) as dst:
                dst.write(arr, 1)
        print(f'  Saved: {out_path}')

# ============================================================
# Validate all outputs
# ============================================================
print(f'\n{"="*70}')
print(f'VALIDATION OF REBUILT RASTERS')
print(f'{"="*70}')

for name, path in [
    ('maize_fraction', f'{maize_dir}/maize_fraction_250m.tif'),
    ('maize_confidence_mean', f'{maize_dir}/maize_confidence_mean_250m.tif'),
    ('maize_confidence_median', f'{maize_dir}/maize_confidence_median_250m.tif'),
    ('temporary_crop_fraction', f'{proj}/data/processed/labels/masks/temporary_crop_fraction_250m.tif'),
    ('active_cropland_fraction', f'{proj}/data/processed/labels/masks/active_cropland_fraction_250m.tif'),
]:
    with rasterio.open(path) as src:
        data = src.read(1)
        valid = data[~np.isnan(data)]
        district_valid = valid[(district_mask.flatten() == 1)[:len(valid)]]
        
        print(f'\n{name}:')
        print(f'  CRS: {src.crs}')
        print(f'  Size: {src.width}x{src.height}')
        print(f'  Transform: {src.transform}')
        print(f'  Bounds: {src.bounds}')
        print(f'  Min: {np.nanmin(data):.6f}')
        print(f'  Max: {np.nanmax(data):.6f}')
        print(f'  Mean: {np.nanmean(data):.6f}')
        print(f'  Cells > 0: {np.sum(valid > 0)}')
        
        if 'confidence' in name:
            pos_valid = valid[valid > 0]
            if len(pos_valid) > 0:
                for q in [5, 25, 50, 75, 90, 95, 99]:
                    print(f'  P{q}: {np.percentile(pos_valid, q):.2f}')

# Verify CRS and transform match master grid
print(f'\n{"="*70}')
print(f'CRS AND TRANSFORM VERIFICATION')
print(f'{"="*70}')

with rasterio.open(grid_path) as grid_src:
    grid_transform = grid_src.transform
    grid_crs = grid_src.crs
    print(f'Master grid CRS: {grid_crs}')
    print(f'Master grid transform: {grid_transform}')
    print(f'Master grid size: {grid_src.width}x{grid_src.height}')
    print(f'Master grid bounds: {grid_src.bounds}')

for name, path in [
    ('maize_fraction', f'{maize_dir}/maize_fraction_250m.tif'),
    ('maize_confidence_mean', f'{maize_dir}/maize_confidence_mean_250m.tif'),
    ('temporary_crop_fraction', f'{proj}/data/processed/labels/masks/temporary_crop_fraction_250m.tif'),
    ('active_cropland_fraction', f'{proj}/data/processed/labels/masks/active_cropland_fraction_250m.tif'),
]:
    with rasterio.open(path) as src:
        crs_match = str(src.crs) == str(grid_crs)
        transform_match = src.transform == grid_transform
        size_match = (src.width == grid_src.width) and (src.height == grid_src.height)
        bounds_match = (abs(src.bounds.left - grid_src.bounds.left) < 1 and
                       abs(src.bounds.right - grid_src.bounds.right) < 1 and
                       abs(src.bounds.top - grid_src.bounds.top) < 1 and
                       abs(src.bounds.bottom - grid_src.bounds.bottom) < 1)
        
        status = 'PASS' if (crs_match and transform_match and size_match and bounds_match) else 'FAIL'
        print(f'\n{name}: {status}')
        print(f'  CRS match: {crs_match} ({src.crs} vs {grid_crs})')
        print(f'  Transform match: {transform_match}')
        print(f'  Size match: {size_match} ({src.width}x{src.height} vs {grid_src.width}x{grid_src.height})')
        print(f'  Bounds match: {bounds_match}')
        if not transform_match:
            print(f'  Source transform: {src.transform}')
