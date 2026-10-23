"""Fix ML evidence raster dimensions — vectorized approach"""
import numpy as np
import rasterio
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding='utf-8')

PROJ = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore')
OUT_RASTER_DIR = PROJ / 'data' / 'processed' / 'predictions' / 'maize'

ref_path = str(PROJ / 'data' / 'processed' / 'rainfall' / 'rainfall_annual_mean_250m.tif')
with rasterio.open(ref_path) as src:
    ref_crs = src.crs
    ref_transform = src.transform
    ref_height = src.height  # 526
    ref_width = src.width    # 281
    ref_profile = src.profile.copy()

print('Reference: height=%d width=%d' % (ref_height, ref_width))

profile = ref_profile.copy()
profile.update(dtype='float32', nodata=-9999, count=1)

raster_files = [
    'maize_ml_environmental_evidence_250m.tif',
    'maize_ml_evidence_agricultural_masked_250m.tif',
    'maize_ml_cv_std_250m.tif',
    'maize_ml_cv_mean_250m.tif',
]

for fname in raster_files:
    fpath = str(OUT_RASTER_DIR / fname)
    with rasterio.open(fpath) as src:
        bad_grid = src.read(1)
        bad_h, bad_w = bad_grid.shape

    if bad_h == ref_height and bad_w == ref_width:
        print('%s: already correct (%dx%d)' % (fname, bad_w, bad_h))
        continue

    print('%s: remapping from (%d,%d) to (%d,%d)' % (fname, bad_w, bad_h, ref_width, ref_height))

    # Vectorized remapping
    bad_row_arr, bad_col_arr = np.meshgrid(np.arange(bad_h), np.arange(bad_w), indexing='ij')
    cell_ids = (bad_row_arr * bad_w + bad_col_arr).ravel()
    bad_vals = bad_grid.ravel()

    correct_row = cell_ids // ref_width
    correct_col = cell_ids % ref_width

    correct_grid = np.full((ref_height, ref_width), -9999, dtype=np.float32)
    valid = (correct_row < ref_height) & (correct_col < ref_width) & np.isfinite(bad_vals) & (bad_vals != -9999)
    correct_grid[correct_row[valid], correct_col[valid]] = bad_vals[valid].astype(np.float32)

    n_valid = ((correct_grid != -9999) & np.isfinite(correct_grid)).sum()
    print('  Valid cells: %d' % n_valid)

    with rasterio.open(fpath, 'w', **profile) as dst:
        dst.write(correct_grid, 1)
    print('  Saved: %s' % fname)

# Verify
print('\n--- Verification ---')
for fname in raster_files:
    fpath = str(OUT_RASTER_DIR / fname)
    with rasterio.open(fpath) as src:
        ok = src.width == ref_width and src.height == ref_height
        print('%s: %dx%d %s' % (fname, src.width, src.height, 'PASS' if ok else 'FAIL'))
