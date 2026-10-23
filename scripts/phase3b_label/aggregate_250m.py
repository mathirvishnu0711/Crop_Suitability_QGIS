"""Steps 6-9: Aggregate WorldCereal 10m to 250m master grid (with CRS transform)"""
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

# Load district mask
with rasterio.open(mask_path) as mask_src:
    district_mask = mask_src.read(1)
    print(f'District mask: {district_mask.shape}, district cells={np.sum(district_mask==1)}')

# Test coordinate transformation
with rasterio.open(grid_path) as grid_src:
    # Transform grid corner to EPSG:4326
    test_x, test_y = xy(grid_transform, 250, 140)
    print(f'\nTest grid point (row=250, col=140): EPSG:32643 = ({test_x:.0f}, {test_y:.0f})')
    
    from pyproj import Transformer
    transformer = Transformer.from_crs('EPSG:32643', 'EPSG:4326', always_xy=True)
    test_lon, test_lat = transformer.transform(test_x, test_y)
    print(f'Transformed to EPSG:4326: ({test_lon:.6f}, {test_lat:.6f})')

def aggregate_10m_to_250m(source_path, district_mask, nodata_value, 
                           is_classification=True, classification_value=None,
                           output_dir=None, output_name=None, band=1):
    """
    Aggregate 10m WorldCereal to 250m master grid with CRS transformation.
    """
    print(f'\nAggregating: {os.path.basename(source_path)} (band {band})')
    
    with rasterio.open(source_path) as src:
        print(f'  Source: {src.width}x{src.height}, CRS={src.crs}, res={src.res[0]:.6f} deg')
        print(f'  Source bounds: {src.bounds}')
        
        # Create transformer from grid CRS to source CRS
        transformer = Transformer.from_crs(str(grid_crs), str(src.crs), always_xy=True)
        
        # Output arrays
        fraction = np.full(grid_shape, np.nan, dtype=np.float32)
        valid_source_frac = np.full(grid_shape, np.nan, dtype=np.float32)
        mean_val = np.full(grid_shape, np.nan, dtype=np.float32)
        median_val = np.full(grid_shape, np.nan, dtype=np.float32)
        
        total_cells = grid_shape[0] * grid_shape[1]
        processed = 0
        skip_count = 0
        success_count = 0
        
        for row in range(grid_shape[0]):
            for col in range(grid_shape[1]):
                processed += 1
                
                if processed % 25000 == 0:
                    print(f'  Processed {processed}/{total_cells} ({100*processed/total_cells:.1f}%), success={success_count}, skip={skip_count}')
                
                # Get 250m cell bounds in grid CRS (EPSG:32643)
                x_min_32643, y_max_32643 = xy(grid_transform, row, col)
                x_max_32643, y_min_32643 = xy(grid_transform, row + 1, col + 1)
                
                # Transform to source CRS (EPSG:4326)
                x_min, y_min = transformer.transform(x_min_32643, y_min_32643)
                x_max, y_max = transformer.transform(x_max_32643, y_max_32643)
                
                # Ensure proper ordering for geographic coords
                if x_min > x_max:
                    x_min, x_max = x_max, x_min
                if y_min > y_max:
                    y_min, y_max = y_max, y_min
                
                # Check if cell intersects source extent
                src_bounds = src.bounds
                if (x_max < src_bounds.left or x_min > src_bounds.right or
                    y_max < src_bounds.bottom or y_min > src_bounds.top):
                    skip_count += 1
                    continue
                
                # Read source pixels within this 250m cell
                try:
                    window = from_bounds(x_min, y_min, x_max, y_max, src.transform)
                    
                    # Limit window size to prevent memory issues
                    if window.width * window.height > 500000:
                        skip_count += 1
                        continue
                    
                    data = src.read(band, window=window)
                    
                    # Mask nodata
                    if nodata_value is not None:
                        valid_mask = data != nodata_value
                    else:
                        valid_mask = data != 0
                    
                    total_source_pixels = valid_mask.sum()
                    
                    if total_source_pixels == 0:
                        skip_count += 1
                        continue
                    
                    valid_source_frac[row, col] = total_source_pixels / data.size
                    
                    if is_classification and classification_value is not None:
                        match_count = ((data == classification_value) & valid_mask).sum()
                        fraction[row, col] = match_count / total_source_pixels
                    else:
                        valid_data = data[valid_mask].astype(float)
                        fraction[row, col] = len(valid_data) / data.size
                        mean_val[row, col] = np.mean(valid_data)
                        median_val[row, col] = np.median(valid_data)
                    
                    success_count += 1
                        
                except Exception as e:
                    skip_count += 1
                    continue
        
        print(f'  Done: success={success_count}, skip={skip_count}')
        
        # Save results
        if output_dir and output_name:
            os.makedirs(output_dir, exist_ok=True)
            
            # Save fraction
            out_path = os.path.join(output_dir, f'{output_name}_fraction_250m.tif')
            with rasterio.open(grid_path) as grid_src:
                profile = grid_src.profile.copy()
                profile.update(dtype='float32', count=1, nodata=np.nan)
                with rasterio.open(out_path, 'w', **profile) as dst:
                    dst.write(fraction, 1)
            print(f'  Saved: {out_path}')
            
            # Save valid source fraction
            out_path2 = os.path.join(output_dir, f'{output_name}_valid_source_fraction_250m.tif')
            with rasterio.open(grid_path) as grid_src:
                profile = grid_src.profile.copy()
                profile.update(dtype='float32', count=1, nodata=np.nan)
                with rasterio.open(out_path2, 'w', **profile) as dst:
                    dst.write(valid_source_frac, 1)
            print(f'  Saved: {out_path2}')
            
            if not is_classification:
                out_path3 = os.path.join(output_dir, f'{output_name}_mean_250m.tif')
                with rasterio.open(grid_path) as grid_src:
                    profile = grid_src.profile.copy()
                    profile.update(dtype='float32', count=1, nodata=np.nan)
                    with rasterio.open(out_path3, 'w', **profile) as dst:
                        dst.write(mean_val, 1)
                print(f'  Saved: {out_path3}')
                
                out_path4 = os.path.join(output_dir, f'{output_name}_median_250m.tif')
                with rasterio.open(grid_path) as grid_src:
                    profile = grid_src.profile.copy()
                    profile.update(dtype='float32', count=1, nodata=np.nan)
                    with rasterio.open(out_path4, 'w', **profile) as dst:
                        dst.write(median_val, 1)
                print(f'  Saved: {out_path4}')
        
        return fraction, valid_source_frac, mean_val, median_val

# ============================================================
# Step 6: Temporary crop mask
# ============================================================
print('\n' + '='*60)
print('STEP 6: TEMPORARY CROP MASK')
print('='*60)

temp_crop_path = os.path.join(wc_dir, 'worldcereal_2021_temporary_crops_coimbatore.tif')
temp_crop_frac, temp_crop_valid, _, _ = aggregate_10m_to_250m(
    temp_crop_path, district_mask, nodata_value=255,
    is_classification=True, classification_value=100,
    output_dir=f'{proj}/data/processed/labels/masks',
    output_name='temporary_crop', band=1
)

# ============================================================
# Step 7: Maize fraction
# ============================================================
print('\n' + '='*60)
print('STEP 7: MAIZE FRACTION')
print('='*60)

maize_path = os.path.join(wc_dir, 'worldcereal_2021_maize_coimbatore.tif')
maize_frac, maize_valid, _, _ = aggregate_10m_to_250m(
    maize_path, district_mask, nodata_value=255,
    is_classification=True, classification_value=100,
    output_dir=f'{proj}/data/processed/labels/maize',
    output_name='maize', band=1
)

# ============================================================
# Step 8: Maize confidence (band 2)
# ============================================================
print('\n' + '='*60)
print('STEP 8: MAIZE CONFIDENCE')
print('='*60)

maize_conf_mean, maize_conf_median, _, _ = aggregate_10m_to_250m(
    maize_path, district_mask, nodata_value=255,
    is_classification=False,
    output_dir=f'{proj}/data/processed/labels/maize',
    output_name='maize_confidence', band=2
)

# ============================================================
# Step 9: Active cropland fraction
# ============================================================
print('\n' + '='*60)
print('STEP 9: ACTIVE CROPLAND FRACTION')
print('='*60)

active_path = os.path.join(wc_dir, 'worldcereal_2021_active_cropland_coimbatore.tif')
active_frac, active_valid, _, _ = aggregate_10m_to_250m(
    active_path, district_mask, nodata_value=255,
    is_classification=True, classification_value=100,
    output_dir=f'{proj}/data/processed/labels/masks',
    output_name='active_cropland', band=1
)

# Summary
print('\n' + '='*60)
print('AGGREGATION SUMMARY')
print('='*60)

district_cells = np.sum(district_mask == 1)
temp_with_data = np.sum(~np.isnan(temp_crop_frac) & (district_mask == 1))
maize_with_data = np.sum(~np.isnan(maize_frac) & (district_mask == 1))
active_with_data = np.sum(~np.isnan(active_frac) & (district_mask == 1))
maize_gt0 = np.sum((maize_frac > 0) & (district_mask == 1))

print(f'District cells: {district_cells}')
print(f'Temp crop cells with data: {temp_with_data} ({100*temp_with_data/district_cells:.1f}%)')
print(f'Maize cells with data: {maize_with_data} ({100*maize_with_data/district_cells:.1f}%)')
print(f'Active cropland cells with data: {active_with_data} ({100*active_with_data/district_cells:.1f}%)')
print(f'Maize fraction > 0: {maize_gt0} ({100*maize_gt0/district_cells:.1f}%)')

if temp_with_data > 0:
    temp_vals = temp_crop_frac[(district_mask == 1) & ~np.isnan(temp_crop_frac)]
    print(f'\nTemp crop fraction stats (district):')
    print(f'  Mean: {np.mean(temp_vals):.4f}')
    print(f'  Max: {np.max(temp_vals):.4f}')
    print(f'  Cells > 0: {np.sum(temp_vals > 0)}')

if maize_with_data > 0:
    maize_vals = maize_frac[(district_mask == 1) & ~np.isnan(maize_frac)]
    print(f'\nMaize fraction stats (district):')
    print(f'  Mean: {np.mean(maize_vals):.6f}')
    print(f'  Max: {np.max(maize_vals):.6f}')
    print(f'  Cells > 0: {np.sum(maize_vals > 0)}')
    print(f'  Cells > 0.1: {np.sum(maize_vals > 0.1)}')
    print(f'  Cells > 0.5: {np.sum(maize_vals > 0.5)}')

if active_with_data > 0:
    active_vals = active_frac[(district_mask == 1) & ~np.isnan(active_frac)]
    print(f'\nActive cropland fraction stats (district):')
    print(f'  Mean: {np.mean(active_vals):.4f}')
    print(f'  Max: {np.max(active_vals):.4f}')
    print(f'  Cells > 0: {np.sum(active_vals > 0)}')
