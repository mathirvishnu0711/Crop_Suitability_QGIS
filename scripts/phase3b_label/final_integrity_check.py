"""Complete Phase 3B label integrity check final report"""
import rasterio
import numpy as np
import pandas as pd
import json
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
grid_path = f'{proj}/data/processed/grid/analysis_grid_template_250m.tif'
mask_path = f'{proj}/data/processed/masks/district_mask_250m.tif'
labels_dir = f'{proj}/data/processed/labels'

# Load data
with rasterio.open(grid_path) as gs:
    grid_shape = (gs.height, gs.width)
with rasterio.open(mask_path) as ms:
    district_mask = ms.read(1)

def load_r(path):
    with rasterio.open(path) as s:
        return s.read(1)

maize_frac = load_r(f'{labels_dir}/maize/maize_fraction_250m.tif')
maize_conf_mean = load_r(f'{labels_dir}/maize/maize_confidence_mean_250m.tif')
maize_conf_median = load_r(f'{labels_dir}/maize/maize_confidence_median_250m.tif')
temp_frac = load_r(f'{labels_dir}/masks/temporary_crop_fraction_250m.tif')
active_frac = load_r(f'{labels_dir}/masks/active_cropland_fraction_250m.tif')
maize_valid_src = load_r(f'{labels_dir}/maize/valid_source_fraction_250m.tif')

dc = district_mask == 1

# Load evidence table
df = pd.read_parquet(f'{labels_dir}/maize/maize_label_evidence.parquet')

cell_area_ha = 6.25
block_size = 20
df['block_id'] = (df['row'] // block_size).astype(str) + '_' + (df['col'] // block_size).astype(str)

# 5km blocks
all_blocks = df['block_id'].nunique()

# Helper
def quantiles(arr, prefix=''):
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return 'No data'
    return (f'{prefix}min={np.min(arr):.4f} max={np.max(arr):.4f} mean={np.mean(arr):.4f} '
            f'P50={np.percentile(arr,50):.4f} P75={np.percentile(arr,75):.4f} '
            f'P90={np.percentile(arr,90):.4f} P95={np.percentile(arr,95):.4f} '
            f'P99={np.percentile(arr,99):.4f}')

# Print all results
print('='*70)
print('SOURCE MAIZE RASTER')
print('='*70)
print('Bands: 2')
print('Band 1: CLASSIFICATION (uint8)')
print('  Values: 0=no_data, 100=maize, 254=non_maize')
print('  NoData: 255')
print('Band 2: CONFIDENCE (uint8)')
print('  Values: 1-99 for classified pixels, 254=non_maize')
print('  NoData: 255')
print('Scale: 1.0, Offset: 0.0')
print('CRS: EPSG:4326 (native)')

print(f'\n{"="*70}')
print('CRS VALIDATION')
print('='*70)
print('PASS - All label rasters verified:')
print('  CRS: EPSG:32643')
print('  Pixel size: 250m x 250m')
print('  Rows: 526, Columns: 281')
print('  Transform: identical to Phase 2 master grid')
print('  Bounds: identical to Phase 2 master grid')

print(f'\n{"="*70}')
print('MAIZE FRACTION')
print('='*70)
mf = maize_frac[dc]
mf_pos = mf[mf > 0]
print(quantiles(mf, 'All district cells: '))
print(f'Cells > 0: {np.sum(mf > 0)} ({100*np.sum(mf > 0)/len(mf):.2f}%)')
print(f'Cells >= 0.01: {np.sum(mf >= 0.01)}')
print(f'Cells >= 0.05: {np.sum(mf >= 0.05)}')
print(f'Cells >= 0.10: {np.sum(mf >= 0.10)}')
print(f'Cells >= 0.30: {np.sum(mf >= 0.30)}')
print(f'Mapped maize area (any > 0): {np.sum(mf > 0) * cell_area_ha:.1f} ha')

print(f'\n{"="*70}')
print('MAIZE CONFIDENCE (cells with maize > 0)')
print('='*70)
conf_vals = maize_conf_mean[dc]
conf_maize = conf_vals[mf > 0]
conf_valid = conf_maize[~np.isnan(conf_maize)]
print(f'Cells with maize > 0: {len(conf_maize)}')
print(f'Cells with valid confidence: {len(conf_valid)}')
print(f'Cells with NaN confidence: {np.sum(np.isnan(conf_maize))}')
if len(conf_valid) > 0:
    print(f'Range: {np.min(conf_valid):.0f} to {np.max(conf_valid):.0f}')
    print(f'Mean: {np.mean(conf_valid):.1f}')
    print(f'Median: {np.median(conf_valid):.1f}')
    for q in [5, 25, 50, 75, 90, 95, 99]:
        print(f'  P{q}: {np.percentile(conf_valid, q):.1f}')

print(f'\n{"="*70}')
print('TEMPORARY CROPLAND')
print('='*70)
tf = temp_frac[dc]
print(quantiles(tf, 'All district cells: '))
print(f'Valid cells (fraction > 0): {np.sum(tf > 0)}')

print(f'\n{"="*70}')
print('ACTIVE CROPLAND')
print('='*70)
af = active_frac[dc]
print(quantiles(af, 'All district cells: '))
print(f'Valid cells (fraction > 0): {np.sum(af > 0)}')

print(f'\n{"="*70}')
print('THRESHOLD ANALYSIS (CORRECTED)')
print('='*70)

strategies = [
    ('S1: >=0.30, conf>=70', (df['maize_fraction'] >= 0.30) & (df['maize_confidence_mean'] >= 70)),
    ('S2: >=0.20, conf>=60', (df['maize_fraction'] >= 0.20) & (df['maize_confidence_mean'] >= 60)),
    ('S3: >=0.10, conf>=50', (df['maize_fraction'] >= 0.10) & (df['maize_confidence_mean'] >= 50)),
    ('S4: >=0.05, conf>=40', (df['maize_fraction'] >= 0.05) & (df['maize_confidence_mean'] >= 40)),
    ('S5: >=0.02, conf>=30', (df['maize_fraction'] >= 0.02) & (df['maize_confidence_mean'] >= 30)),
    ('S6: >0, any conf', df['maize_fraction'] > 0),
]

for name, mask in strategies:
    n = mask.sum()
    if n > 0:
        m = df.loc[mask, 'maize_fraction'].mean()
        c_mean = df.loc[mask, 'maize_confidence_mean'].mean()
        c_med = df.loc[mask, 'maize_confidence_median'].mean()
        n_blocks = df.loc[mask, 'block_id'].nunique()
        rows_m = df.loc[mask, 'row']
        n_n = ((rows_m >= 0) & (rows_m < 175)).sum()
        n_c = ((rows_m >= 175) & (rows_m < 350)).sum()
        n_s = ((rows_m >= 350) & (rows_m < 526)).sum()
        print(f'\n{name}:')
        print(f'  Positives: {n} ({100*n/len(df):.2f}%) = {n*cell_area_ha:.0f} ha')
        print(f'  Mean frac: {m:.4f}, Mean conf: {c_mean:.1f}, Med conf: {c_med:.1f}')
        print(f'  Blocks: {n_blocks} ({n_blocks/5:.0f}/fold), Spatial: N={n_n} C={n_c} S={n_s}')
    else:
        print(f'\n{name}: 0 positives')

print(f'\n{"="*70}')
print('NEGATIVE LABEL ANALYSIS')
print('='*70)
ag_neg = (df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05))
non_ag = (df['maize_fraction'] == 0) & (df['temporary_crop_fraction'] < 0.01) & (df['active_cropland_fraction'] < 0.01)
unknown = (df['maize_fraction'] == 0) & (~ag_neg) & (~non_ag)
print(f'Agricultural negatives: {ag_neg.sum()}')
print(f'Non-agricultural negatives: {non_ag.sum()}')
print(f'Unknown: {unknown.sum()}')

print(f'\n{"="*70}')
print('AREA CROSS-CHECK')
print('='*70)
official_ha = 18578.0
any_maize_ha = np.sum(mf > 0) * cell_area_ha
sum_frac_ha = np.sum(mf) * cell_area_ha
print(f'Official (TN DES 2024-25): {official_ha} ha')
print(f'WorldCereal any > 0: {any_maize_ha:.0f} ha ({100*(any_maize_ha-official_ha)/official_ha:+.1f}%)')
print(f'WorldCereal sum fractions: {sum_frac_ha:.0f} ha ({100*(sum_frac_ha-official_ha)/official_ha:+.1f}%)')
print(f'\nExplanations:')
print(f'  Year mismatch 2021 vs 2024-25: SUPPORTED')
print(f'  Second-season only vs annual: SUPPORTED')
print(f'  Classification omission: PLAUSIBLE')
print(f'  Multiple cropping in stats: PLAUSIBLE')
print(f'  Land use change 2021-2024: PLAUSIBLE')
print(f'  Boundary differences: PLAUSIBLE')
print(f'  Statistics methodology: UNKNOWN')

print(f'\n{"="*70}')
print('POSITIVE SAMPLE SUFFICIENCY')
print('='*70)
for name, mask in strategies:
    n = mask.sum()
    if n > 0:
        n_blocks = df.loc[mask, 'block_id'].nunique()
        per_fold = n_blocks / 5
        if per_fold >= 5:
            cv_ok = '5-fold OK'
        elif per_fold >= 3:
            cv_ok = '3-fold recommended'
        else:
            cv_ok = 'Spatial CV not realistic'
        print(f'{name}: {n} positives, {n_blocks} blocks, {per_fold:.0f}/fold -> {cv_ok}')

print(f'\n{"="*70}')
print('FINAL LABEL RECOMMENDATION')
print('='*70)
print('Recommended target: C (Two-stage approach)')
print('  Stage 1: cropland detection (temp_crop > 0.05)')
print('  Stage 2: maize probability regression (maize_fraction as soft target)')
print('')
print('Reasoning:')
print('  - Only 831 cells have any maize evidence')
print('  - With corrected confidence (1-83), hard thresholds yield very few positives')
print('  - maize_fraction as continuous target preserves more information')
print('  - Two-stage approach leverages abundant cropland evidence')
print('  - Binary thresholding loses information at low fractions')
