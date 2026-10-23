"""Rebuild evidence table and run complete threshold analysis with correct confidence"""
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

# Load master grid
with rasterio.open(grid_path) as src:
    grid_shape = (src.height, src.width)

# Load district mask
with rasterio.open(mask_path) as src:
    district_mask = src.read(1)

# Load all rebuilt label rasters
def load_raster(path):
    with rasterio.open(path) as src:
        return src.read(1)

temp_crop_frac = load_raster(f'{labels_dir}/masks/temporary_crop_fraction_250m.tif')
maize_frac = load_raster(f'{labels_dir}/maize/maize_fraction_250m.tif')
maize_conf_mean = load_raster(f'{labels_dir}/maize/maize_confidence_mean_250m.tif')
maize_conf_median = load_raster(f'{labels_dir}/maize/maize_confidence_median_250m.tif')
active_frac = load_raster(f'{labels_dir}/masks/active_cropland_fraction_250m.tif')
maize_valid_src = load_raster(f'{labels_dir}/maize/valid_source_fraction_250m.tif')
temp_valid_src = load_raster(f'{labels_dir}/masks/temporary_crop_valid_source_fraction_250m.tif')
active_valid_src = load_raster(f'{labels_dir}/masks/active_cropland_valid_source_fraction_250m.tif')

print('Loaded all rebuilt rasters')

# Build evidence table
district_cells = (district_mask == 1)
rows_arr, cols_arr = np.meshgrid(np.arange(grid_shape[0]), np.arange(grid_shape[1]), indexing='ij')
cell_ids = rows_arr * grid_shape[1] + cols_arr

df = pd.DataFrame({
    'cell_id': cell_ids[district_cells].flatten(),
    'row': rows_arr[district_cells].flatten(),
    'col': cols_arr[district_cells].flatten(),
    'temporary_crop_fraction': temp_crop_frac[district_cells].flatten(),
    'maize_fraction': maize_frac[district_cells].flatten(),
    'maize_confidence_mean': maize_conf_mean[district_cells].flatten(),
    'maize_confidence_median': maize_conf_median[district_cells].flatten(),
    'active_cropland_fraction': active_frac[district_cells].flatten(),
    'source_valid_fraction_maize': maize_valid_src[district_cells].flatten(),
    'source_valid_fraction_temp': temp_valid_src[district_cells].flatten(),
    'source_valid_fraction_active': active_valid_src[district_cells].flatten(),
    'worldcereal_year': 2021,
    'worldcereal_season': 'tc-maize-second',
    'worldcereal_aez': 11047
})

df = df.replace([np.inf, -np.inf], np.nan)

# Save evidence table
evidence_path = f'{labels_dir}/maize/maize_label_evidence.parquet'
df.to_parquet(evidence_path, index=False)
print(f'Saved evidence table: {evidence_path} ({len(df)} rows)')

# ============================================================
# CORRECTED THRESHOLD ANALYSIS
# ============================================================
print(f'\n{"="*70}')
print(f'CORRECTED MAIZE FRACTION DISTRIBUTION')
print(f'{"="*70}')

maize = df['maize_fraction'].values
print(f'Total district cells: {len(df)}')
print(f'Cells with maize = 0: {(maize == 0).sum()} ({100*(maize == 0).sum()/len(df):.1f}%)')
print(f'Cells with maize > 0: {(maize > 0).sum()} ({100*(maize > 0).sum()/len(df):.1f}%)')

maize_pos = maize[maize > 0]
if len(maize_pos) > 0:
    print(f'\nMaize fraction quantiles (among {len(maize_pos)} cells with maize > 0):')
    for q in [5, 25, 50, 75, 90, 95, 99]:
        print(f'  P{q}: {np.percentile(maize_pos, q):.6f}')
    print(f'  Max: {np.max(maize_pos):.6f}')

print(f'\n{"="*70}')
print(f'CORRECTED CONFIDENCE DISTRIBUTION')
print(f'{"="*70}')

conf = df['maize_confidence_mean'].values
conf_pos = conf[maize > 0]
print(f'Cells with maize > 0: {len(conf_pos)}')
print(f'Confidence range: {np.min(conf_pos):.1f} to {np.max(conf_pos):.1f}')
print(f'Confidence mean: {np.mean(conf_pos):.1f}')
print(f'Confidence quantiles:')
for q in [5, 25, 50, 75, 90, 95, 99]:
    print(f'  P{q}: {np.percentile(conf_pos, q):.1f}')

# ============================================================
# CANDIDATE THRESHOLD STRATEGIES (CORRECTED)
# ============================================================
print(f'\n{"="*70}')
print(f'CANDIDATE THRESHOLD STRATEGIES (CORRECTED CONFIDENCE)')
print(f'{"="*70}')

cell_area_ha = 6.25

frac_thresholds = [0.001, 0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50]
conf_thresholds = [0, 30, 40, 50, 60, 70, 80]

print(f'\n{"Maize Frac":>12} {"Conf>=0":>10} {"Conf>=30":>10} {"Conf>=40":>10} {"Conf>=50":>10} {"Conf>=60":>10} {"Conf>=70":>10} {"Conf>=80":>10}')
print('-' * 92)

for frac_t in frac_thresholds:
    row = [f'>={frac_t:.3f}' if frac_t < 0.01 else f'>={frac_t:.2f}']
    for conf_t in [0, 30, 40, 50, 60, 70, 80]:
        if conf_t == 0:
            count = (df['maize_fraction'] >= frac_t).sum()
        else:
            count = ((df['maize_fraction'] >= frac_t) & (df['maize_confidence_mean'] >= conf_t)).sum()
        row.append(f'{count:>10}')
    print(' '.join(row))

# Detailed strategy analysis
print(f'\n\n{"="*70}')
print(f'DETAILED STRATEGY ANALYSIS')
print(f'{"="*70}')

# 5km block assignment for spatial analysis
block_size_cells = 20  # 20 cells * 250m = 5km
df['block_row'] = (df['row'] // block_size_cells)
df['block_col'] = (df['col'] // block_size_cells)
df['block_id'] = df['block_row'].astype(str) + '_' + df['block_col'].astype(str)

strategies = [
    {
        'name': 'S1: Very Conservative',
        'desc': 'maize_fraction >= 0.30 AND confidence >= 70',
        'filter': (df['maize_fraction'] >= 0.30) & (df['maize_confidence_mean'] >= 70),
    },
    {
        'name': 'S2: Conservative',
        'desc': 'maize_fraction >= 0.20 AND confidence >= 60',
        'filter': (df['maize_fraction'] >= 0.20) & (df['maize_confidence_mean'] >= 60),
    },
    {
        'name': 'S3: Moderate',
        'desc': 'maize_fraction >= 0.10 AND confidence >= 50',
        'filter': (df['maize_fraction'] >= 0.10) & (df['maize_confidence_mean'] >= 50),
    },
    {
        'name': 'S4: Inclusive Fraction',
        'desc': 'maize_fraction >= 0.05 AND confidence >= 40',
        'filter': (df['maize_fraction'] >= 0.05) & (df['maize_confidence_mean'] >= 40),
    },
    {
        'name': 'S5: Low Threshold',
        'desc': 'maize_fraction >= 0.02 AND confidence >= 30',
        'filter': (df['maize_fraction'] >= 0.02) & (df['maize_confidence_mean'] >= 30),
    },
    {
        'name': 'S6: Any Maize',
        'desc': 'maize_fraction > 0 (any confidence)',
        'filter': (df['maize_fraction'] > 0),
    },
]

for strat in strategies:
    mask = strat['filter']
    count = mask.sum()
    area_ha = count * cell_area_ha
    
    if count > 0:
        rows = df.loc[mask, 'row']
        n_north = ((rows >= 0) & (rows < 175)).sum()
        n_central = ((rows >= 175) & (rows < 350)).sum()
        n_south = ((rows >= 350) & (rows < 526)).sum()
        
        mean_conf = df.loc[mask, 'maize_confidence_mean'].mean()
        median_conf = df.loc[mask, 'maize_confidence_median'].mean()
        mean_frac = df.loc[mask, 'maize_fraction'].mean()
        
        n_blocks = df.loc[mask, 'block_id'].nunique()
        
        # Positives per fold (5-fold)
        blocks_per_fold = n_blocks / 5
    else:
        n_north = n_central = n_south = 0
        mean_conf = median_conf = mean_frac = 0
        n_blocks = 0
        blocks_per_fold = 0
    
    print(f'\n{strat["name"]}')
    print(f'  Criteria: {strat["desc"]}')
    print(f'  Positive cells: {count} ({100*count/len(df):.2f}%)')
    print(f'  Approx area: {area_ha:.1f} ha')
    print(f'  Mean fraction: {mean_frac:.4f}')
    print(f'  Mean confidence: {mean_conf:.1f}')
    print(f'  Median confidence: {median_conf:.1f}')
    print(f'  Spatial: N={n_north} C={n_central} S={n_south}')
    print(f'  Occupied 5km blocks: {n_blocks}')
    print(f'  Approx positives per fold: {blocks_per_fold:.0f} blocks')
    
    if count >= 50 and mean_conf >= 40:
        print(f'  Suitability: GOOD')
    elif count >= 20:
        print(f'  Suitability: MARGINAL (few positives)')
    else:
        print(f'  Suitability: LOW (too few positives)')

# ============================================================
# NEGATIVE LABEL ANALYSIS
# ============================================================
print(f'\n\n{"="*70}')
print(f'NEGATIVE LABEL ANALYSIS')
print(f'{"="*70}')

# Agricultural cells without maize
ag_neg = (df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05))
# Non-agricultural cells
non_ag = (df['maize_fraction'] == 0) & (df['temporary_crop_fraction'] < 0.01) & (df['active_cropland_fraction'] < 0.01)
# Unknown cells
unknown = (df['maize_fraction'] == 0) & (~ag_neg) & (~non_ag)

print(f'Agricultural negatives (temp>0.05 OR active>0.05, no maize): {ag_neg.sum()}')
print(f'Non-agricultural negatives (temp<0.01 AND active<0.01): {non_ag.sum()}')
print(f'Unknown cells: {unknown.sum()}')

# ============================================================
# AREA CROSS-CHECK (CORRECTED)
# ============================================================
print(f'\n\n{"="*70}')
print(f'AREA CROSS-CHECK (CORRECTED)')
print(f'{"="*70}')

official_ha = 18578.0

# Method 1: Count cells with any maize
any_maize_cells = (df['maize_fraction'] > 0).sum()
any_maize_ha = any_maize_cells * cell_area_ha

# Method 2: Sum of fractions
sum_frac_ha = df['maize_fraction'].sum() * cell_area_ha

# Method 3: Cells with maize >= 0.1
strong_cells = (df['maize_fraction'] >= 0.1).sum()
strong_ha = strong_cells * cell_area_ha

# Method 4: Cells with maize >= 0.05
moderate_cells = (df['maize_fraction'] >= 0.05).sum()
moderate_ha = moderate_cells * cell_area_ha

print(f'Official maize area (TN DES 2024-25): {official_ha} ha')
print(f'\nWorldCereal estimates:')
print(f'  Any maize > 0: {any_maize_cells} cells = {any_maize_ha:.1f} ha ({100*(any_maize_ha-official_ha)/official_ha:+.1f}%)')
print(f'  Sum of fractions: {df["maize_fraction"].sum():.4f} = {sum_frac_ha:.1f} ha ({100*(sum_frac_ha-official_ha)/official_ha:+.1f}%)')
print(f'  Maize >= 0.05: {moderate_cells} cells = {moderate_ha:.1f} ha ({100*(moderate_ha-official_ha)/official_ha:+.1f}%)')
print(f'  Maize >= 0.10: {strong_cells} cells = {strong_ha:.1f} ha ({100*(strong_ha-official_ha)/official_ha:+.1f}%)')

print(f'\nPossible explanations for discrepancy:')
print(f'  1. YEAR MISMATCH [SUPPORTED]: WorldCereal=2021, Official=2024-25')
print(f'  2. SEASONAL SCOPE [SUPPORTED]: WorldCereal=second season only (May-Oct)')
print(f'     Official=annual (includes all maize seasons)')
print(f'  3. CLASSIFICATION OMISSION [PLAUSIBLE]: 10m resolution may miss')
print(f'     small/fragmented fields, mixed pixels, cloud gaps')
print(f'  4. MULTIPLE CROPPING [PLAUSIBLE]: Official stats may count')
print(f'     sown area (multiple plantings on same field)')
print(f'  5. LAND USE CHANGE [PLAUSIBLE]: Agricultural expansion/contraction')
print(f'     2021-2024')
print(f'  6. BOUNDARY DIFFERENCES [PLAUSIBLE]: Small differences between')
print(f'     WorldCereal AOI and official district boundary')
print(f'  7. STATISTICS METHODOLOGY [UNKNOWN]: TN DES survey methodology')
print(f'     may differ from actual harvested area')

# Save corrected summary
summary = {
    'maize_fraction': {
        'min': float(np.nanmin(maize_frac[district_cells])),
        'max': float(np.nanmax(maize_frac[district_cells])),
        'mean': float(np.nanmean(maize_frac[district_cells])),
        'cells_gt0': int(np.sum(maize_frac[district_cells] > 0)),
    },
    'confidence': {
        'min': float(np.nanmin(maize_conf_mean[district_cells][maize_frac[district_cells] > 0])) if np.any(maize_frac[district_cells] > 0) else None,
        'max': float(np.nanmax(maize_conf_mean[district_cells][maize_frac[district_cells] > 0])) if np.any(maize_frac[district_cells] > 0) else None,
        'mean': float(np.nanmean(maize_conf_mean[district_cells][maize_frac[district_cells] > 0])) if np.any(maize_frac[district_cells] > 0) else None,
        'p50': float(np.percentile(maize_conf_mean[district_cells][maize_frac[district_cells] > 0], 50)) if np.any(maize_frac[district_cells] > 0) else None,
        'p90': float(np.percentile(maize_conf_mean[district_cells][maize_frac[district_cells] > 0], 90)) if np.any(maize_frac[district_cells] > 0) else None,
    },
    'area_crosscheck': {
        'official_ha': official_ha,
        'worldcereal_any_maize_ha': float(any_maize_ha),
        'worldcereal_sum_fractions_ha': float(sum_frac_ha),
    }
}

summary_path = f'{labels_dir}/maize/corrected_label_summary.json'
with open(summary_path, 'w') as f:
    json.dump(summary, f, indent=2)
print(f'\nSaved corrected summary: {summary_path}')
