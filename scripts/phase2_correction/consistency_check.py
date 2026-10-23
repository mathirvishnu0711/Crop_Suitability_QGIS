"""Phase 2 Consistency Check - investigate soil missingness vs valid mask"""
import rasterio
import numpy as np
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'

# Load district mask
with rasterio.open(os.path.join(proj, 'data/processed/masks/district_mask_250m.tif')) as src:
    district = src.read(1)
    district_mask = district > 0

district_cells = int(np.sum(district_mask))
print(f'District mask cells: {district_cells}')

# Load valid feature mask
with rasterio.open(os.path.join(proj, 'data/processed/masks/valid_feature_mask_250m.tif')) as src:
    valid_mask = src.read(1)
    valid_cells = int(np.sum(valid_mask > 0))
    invalid_cells = district_cells - valid_cells

print(f'Valid mask cells: {valid_cells}')
print(f'Invalid cells: {invalid_cells}')
print()

# Check each soil raster
soil_files = [
    ('soil_ph_250m.tif', 'Soil pH'),
    ('soil_nitrogen_250m.tif', 'Nitrogen'),
    ('soil_soc_250m.tif', 'SOC'),
    ('soil_sand_250m.tif', 'Sand'),
    ('soil_silt_250m.tif', 'Silt'),
    ('soil_clay_250m.tif', 'Clay'),
    ('soil_cec_250m.tif', 'CEC'),
    ('soil_bulk_density_250m.tif', 'Bulk Density'),
]

print('Soil raster analysis (inside district only):')
print('-' * 70)
header = '{:<25} {:>8} {:>8} {:>8} {:>8}'.format('Raster', 'Total', 'Valid', 'NoData', '%NoData')
print(header)
print('-' * 70)

all_nodata_counts = {}
for fname, label in soil_files:
    path = os.path.join(proj, 'data/processed/soil', fname)
    with rasterio.open(path) as src:
        data = src.read(1)
        nodata = src.nodata
        
        if nodata is not None:
            nodata_in_district = int(np.sum(district_mask & ((data == nodata) | np.isnan(data))))
        else:
            nodata_in_district = int(np.sum(district_mask & np.isnan(data)))
        
        valid_in_district = district_cells - nodata_in_district
        pct = nodata_in_district / district_cells * 100
        all_nodata_counts[label] = nodata_in_district
        
        row = '{:<25} {:>8} {:>8} {:>8} {:>7.1f}%'.format(
            label, district_cells, valid_in_district, nodata_in_district, pct)
        print(row)

print()
print('Detailed NoData check for first soil raster (pH):')
path = os.path.join(proj, 'data/processed/soil', 'soil_ph_250m.tif')
with rasterio.open(path) as src:
    data = src.read(1)
    nodata = src.nodata
    print(f'  nodata value in file: {nodata}')
    print(f'  dtype: {data.dtype}')
    inside = data[district_mask]
    print(f'  cells inside district: {len(inside)}')
    print(f'  min: {np.nanmin(inside):.3f}')
    print(f'  max: {np.nanmax(inside):.3f}')
    print(f'  mean: {np.nanmean(inside):.3f}')
    if nodata is not None:
        exact_nodata = int(np.sum(inside == nodata))
        nan_count = int(np.sum(np.isnan(inside)))
        print(f'  exact nodata value matches: {exact_nodata}')
        print(f'  NaN values: {nan_count}')
        print(f'  total NoData: {exact_nodata + nan_count}')

print()
print('Now checking valid_feature_mask construction logic...')
print()

# Check all feature layers that should be in the valid mask
# The valid mask was created requiring ALL features to be valid
# Let's check each core feature layer

core_features = [
    ('data/processed/terrain/elevation_mean_250m.tif', 'elevation_mean'),
    ('data/processed/terrain/elevation_std_250m.tif', 'elevation_std'),
    ('data/processed/terrain/slope_mean_250m.tif', 'slope_mean'),
    ('data/processed/terrain/slope_max_250m.tif', 'slope_max'),
    ('data/processed/terrain/eastness_mean_250m.tif', 'eastness_mean'),
    ('data/processed/terrain/northness_mean_250m.tif', 'northness_mean'),
    ('data/processed/soil/soil_ph_250m.tif', 'soil_ph'),
    ('data/processed/soil/soil_nitrogen_250m.tif', 'soil_nitrogen'),
    ('data/processed/soil/soil_soc_250m.tif', 'soil_soc'),
    ('data/processed/soil/soil_sand_250m.tif', 'soil_sand'),
    ('data/processed/soil/soil_silt_250m.tif', 'soil_silt'),
    ('data/processed/soil/soil_clay_250m.tif', 'soil_clay'),
    ('data/processed/soil/soil_cec_250m.tif', 'soil_cec'),
    ('data/processed/soil/soil_bulk_density_250m.tif', 'soil_bulk_density'),
    ('data/processed/rainfall/rainfall_annual_mean_250m.tif', 'rainfall_annual_mean'),
]

print('Per-feature NoData inside district:')
print('-' * 70)
header2 = '{:<25} {:>8} {:>8} {:>7}'.format('Feature', 'Valid', 'NoData', '%NoData')
print(header2)
print('-' * 70)

feature_nodata = {}
for fpath, label in core_features:
    full = os.path.join(proj, fpath)
    with rasterio.open(full) as src:
        data = src.read(1)
        nd = src.nodata
        if nd is not None:
            nodata_count = int(np.sum(district_mask & ((data == nd) | np.isnan(data))))
        else:
            nodata_count = int(np.sum(district_mask & np.isnan(data)))
        valid_count = district_cells - nodata_count
        pct = nodata_count / district_cells * 100
        feature_nodata[label] = nodata_count
        row = '{:<25} {:>8} {:>8} {:>6.1f}%'.format(label, valid_count, nodata_count, pct)
        print(row)

print()

# The valid mask is supposed to require ALL features to be valid
# So invalid cells = union of all per-feature NoData cells
# But with rasters, if the same cells are NoData across all soil variables,
# the union is just that set

# Check: how many cells are NoData in ANY feature?
print('Computing union of all NoData cells...')
combined_invalid = np.zeros_like(district_mask, dtype=bool)

for fpath, label in core_features:
    full = os.path.join(proj, fpath)
    with rasterio.open(full) as src:
        data = src.read(1)
        nd = src.nodata
        if nd is not None:
            feat_invalid = district_mask & ((data == nd) | np.isnan(data))
        else:
            feat_invalid = district_mask & np.isnan(data)
        combined_invalid |= feat_invalid

union_invalid = int(np.sum(combined_invalid))
union_valid = district_cells - union_invalid

print(f'Union of ALL NoData (any feature) inside district: {union_invalid}')
print(f'Union valid cells: {union_valid}')
print()

# Check what the actual valid_feature_mask says
with rasterio.open(os.path.join(proj, 'data/processed/masks/valid_feature_mask_250m.tif')) as src:
    vmask = src.read(1)
    actual_valid = int(np.sum((vmask > 0) & district_mask))
    actual_invalid = district_cells - actual_valid

print(f'Actual valid_feature_mask valid cells: {actual_valid}')
print(f'Actual valid_feature_mask invalid cells: {actual_invalid}')
print()

# Check if they match
if actual_invalid == union_invalid:
    print('MASK LOGIC: MATCH - valid_feature_mask correctly reflects union of all NoData')
else:
    print(f'MASK LOGIC: MISMATCH - mask says {actual_invalid} invalid, computed union says {union_invalid}')

# Also check: where does the 20.4% come from?
print()
print('Checking where 20.4% came from...')
# Full raster extent analysis
with rasterio.open(os.path.join(proj, 'data/processed/soil/soil_ph_250m.tif')) as src:
    data = src.read(1)
    nd = src.nodata
    total_cells = data.size
    if nd is not None:
        total_nodata = int(np.sum((data == nd) | np.isnan(data)))
    else:
        total_nodata = int(np.sum(np.isnan(data)))
    pct_full = total_nodata / total_cells * 100
    print(f'Soil pH full raster: {total_cells} total, {total_nodata} NoData ({pct_full:.1f}%)')
    print(f'  => This is likely the source of the 20.4% figure (full raster, not district-only)')
