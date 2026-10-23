"""Steps 10-13: Label evidence table, thresholds, sample counts, cross-check"""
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
    grid_bounds = src.bounds
    grid_transform = src.transform

# Load district mask
with rasterio.open(mask_path) as src:
    district_mask = src.read(1)

# Load all label rasters
def load_raster(path):
    with rasterio.open(path) as src:
        return src.read(1)

temp_crop_frac = load_raster(f'{labels_dir}/masks/temporary_crop_fraction_250m.tif')
maize_frac = load_raster(f'{labels_dir}/maize/maize_fraction_250m.tif')
maize_conf_mean = load_raster(f'{labels_dir}/maize/maize_confidence_mean_250m.tif')
maize_conf_median = load_raster(f'{labels_dir}/maize/maize_confidence_median_250m.tif')
active_frac = load_raster(f'{labels_dir}/masks/active_cropland_fraction_250m.tif')
temp_crop_valid = load_raster(f'{labels_dir}/masks/temporary_crop_valid_source_fraction_250m.tif')
maize_valid = load_raster(f'{labels_dir}/maize/maize_valid_source_fraction_250m.tif')
active_valid = load_raster(f'{labels_dir}/masks/active_cropland_valid_source_fraction_250m.tif')

print('Loaded all label rasters')

# ============================================================
# Step 10: Build maize label evidence table
# ============================================================
print('\n' + '='*60)
print('STEP 10: MAIZE LABEL EVIDENCE TABLE')
print('='*60)

# Create cell IDs
rows_arr, cols_arr = np.meshgrid(np.arange(grid_shape[0]), np.arange(grid_shape[1]), indexing='ij')
cell_ids = rows_arr * grid_shape[1] + cols_arr

# Build DataFrame for district cells
district_cells = (district_mask == 1)
df = pd.DataFrame({
    'cell_id': cell_ids[district_cells].flatten(),
    'row': rows_arr[district_cells].flatten(),
    'col': cols_arr[district_cells].flatten(),
    'temporary_crop_fraction': temp_crop_frac[district_cells].flatten(),
    'maize_fraction': maize_frac[district_cells].flatten(),
    'maize_confidence_mean': maize_conf_mean[district_cells].flatten(),
    'maize_confidence_median': maize_conf_median[district_cells].flatten(),
    'active_cropland_fraction': active_frac[district_cells].flatten(),
    'source_valid_fraction_temp': temp_crop_valid[district_cells].flatten(),
    'source_valid_fraction_maize': maize_valid[district_cells].flatten(),
    'source_valid_fraction_active': active_valid[district_cells].flatten(),
    'worldcereal_year': 2021,
    'worldcereal_season': 'tc-maize-second',
    'worldcereal_aez': 11047
})

# Replace inf with nan
df = df.replace([np.inf, -np.inf], np.nan)

# Save evidence table
evidence_path = f'{labels_dir}/maize/maize_label_evidence.parquet'
df.to_parquet(evidence_path, index=False)
print(f'Saved evidence table: {evidence_path}')
print(f'Rows: {len(df)}')
print(f'Columns: {list(df.columns)}')

# Preview
print(f'\nFirst 5 rows:')
print(df.head())

# ============================================================
# Step 11: Label confidence categories + threshold analysis
# ============================================================
print('\n' + '='*60)
print('STEP 11: LABEL CONFIDENCE CATEGORIES + THRESHOLDS')
print('='*60)

# Distribution of maize fraction
print('\nMaize fraction distribution (district cells):')
maize_vals = df['maize_fraction'].values
print(f'  NaN: {np.sum(np.isnan(maize_vals))}')
print(f'  0: {np.sum(maize_vals == 0)}')
print(f'  >0 to <=0.1: {np.sum((maize_vals > 0) & (maize_vals <= 0.1))}')
print(f'  >0.1 to <=0.3: {np.sum((maize_vals > 0.1) & (maize_vals <= 0.3))}')
print(f'  >0.3 to <=0.5: {np.sum((maize_vals > 0.3) & (maize_vals <= 0.5))}')
print(f'  >0.5 to <=0.7: {np.sum((maize_vals > 0.5) & (maize_vals <= 0.7))}')
print(f'  >0.7: {np.sum(maize_vals > 0.7)}')

# Distribution of maize confidence
conf_vals = df['maize_confidence_mean'].values
print(f'\nMaize confidence distribution (cells with maize > 0):')
maize_positive = df[df['maize_fraction'] > 0]
if len(maize_positive) > 0:
    print(f'  Mean confidence: {maize_positive["maize_confidence_mean"].mean():.1f}')
    print(f'  Min confidence: {maize_positive["maize_confidence_mean"].min():.1f}')
    print(f'  Max confidence: {maize_positive["maize_confidence_mean"].max():.1f}')
    print(f'  Cells with conf >= 50: {(maize_positive["maize_confidence_mean"] >= 50).sum()}')
    print(f'  Cells with conf >= 70: {(maize_positive["maize_confidence_mean"] >= 70).sum()}')
    print(f'  Cells with conf >= 90: {(maize_positive["maize_confidence_mean"] >= 90).sum()}')

# Define evidence categories
# WorldCereal confidence: 0-100 scale
# Strong positive: high maize fraction + high confidence
# Weak positive: moderate maize fraction or moderate confidence
# Strong negative: zero maize fraction, high temp crop or active cropland
# Unknown: low data quality or ambiguous

# Test multiple threshold strategies
strategies = [
    {
        'name': 'Strategy A: Conservative',
        'desc': 'Maize fraction >= 0.3 AND confidence >= 70',
        'strong_pos': (df['maize_fraction'] >= 0.3) & (df['maize_confidence_mean'] >= 70),
        'weak_pos': (df['maize_fraction'] >= 0.1) & (df['maize_fraction'] < 0.3) & (df['maize_confidence_mean'] >= 50),
        'strong_neg': (df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.1) | (df['active_cropland_fraction'] > 0.1)),
        'unknown': ~((df['maize_fraction'] >= 0.3) & (df['maize_confidence_mean'] >= 70)) & 
                   ~((df['maize_fraction'] >= 0.1) & (df['maize_fraction'] < 0.3) & (df['maize_confidence_mean'] >= 50)) &
                   ~((df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.1) | (df['active_cropland_fraction'] > 0.1)))
    },
    {
        'name': 'Strategy B: Balanced',
        'desc': 'Maize fraction >= 0.1 OR confidence >= 50',
        'strong_pos': (df['maize_fraction'] >= 0.3) & (df['maize_confidence_mean'] >= 50),
        'weak_pos': (df['maize_fraction'] > 0) & (df['maize_fraction'] < 0.3),
        'strong_neg': (df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05)),
        'unknown': ~((df['maize_fraction'] >= 0.3) & (df['maize_confidence_mean'] >= 50)) &
                   ~((df['maize_fraction'] > 0) & (df['maize_fraction'] < 0.3)) &
                   ~((df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05)))
    },
    {
        'name': 'Strategy C: Inclusive',
        'desc': 'Any maize > 0 as weak positive',
        'strong_pos': (df['maize_fraction'] >= 0.5) & (df['maize_confidence_mean'] >= 70),
        'weak_pos': (df['maize_fraction'] > 0) & (df['maize_fraction'] < 0.5),
        'strong_neg': (df['maize_fraction'] == 0) & (df['source_valid_fraction_maize'] > 0.5),
        'unknown': ~((df['maize_fraction'] >= 0.5) & (df['maize_confidence_mean'] >= 70)) &
                   ~((df['maize_fraction'] > 0) & (df['maize_fraction'] < 0.5)) &
                   ~((df['maize_fraction'] == 0) & (df['source_valid_fraction_maize'] > 0.5))
    }
]

print('\nThreshold Strategy Comparison:')
print('-' * 60)

for strat in strategies:
    sp = strat['strong_pos'].sum()
    wp = strat['weak_pos'].sum()
    sn = strat['strong_neg'].sum()
    unk = strat['unknown'].sum()
    total = sp + wp + sn + unk
    print(f'\n{strat["name"]}')
    print(f'  {strat["desc"]}')
    print(f'  Strong positive: {sp} ({100*sp/len(df):.1f}%)')
    print(f'  Weak positive:   {wp} ({100*wp/len(df):.1f}%)')
    print(f'  Strong negative: {sn} ({100*sn/len(df):.1f}%)')
    print(f'  Unknown:         {unk} ({100*unk/len(df):.1f}%)')
    print(f'  Total:           {total}')

# Apply recommended strategy (Balanced)
print('\n\nApplying Strategy B (Balanced) as recommended:')
df['label_category'] = 'UNKNOWN'
df.loc[strategies[1]['strong_pos'], 'label_category'] = 'STRONG_POSITIVE'
df.loc[strategies[1]['weak_pos'], 'label_category'] = 'WEAK_POSITIVE'
df.loc[strategies[1]['strong_neg'], 'label_category'] = 'STRONG_NEGATIVE'

# Save updated evidence table
df.to_parquet(evidence_path, index=False)
print(f'Updated evidence table: {evidence_path}')

# ============================================================
# Step 12: Sample count analysis
# ============================================================
print('\n' + '='*60)
print('STEP 12: SAMPLE COUNT ANALYSIS')
print('='*60)

print(f'\nDistrict cells: {len(df)}')
print(f'Cells with valid WorldCereal coverage: {(df["source_valid_fraction_maize"] > 0).sum()}')
print(f'Cells with temporary crop evidence: {(df["temporary_crop_fraction"] > 0).sum()}')
print(f'Cells with maize > 0: {(df["maize_fraction"] > 0).sum()}')
print(f'Cells with maize >= 0.1: {(df["maize_fraction"] >= 0.1).sum()}')
print(f'Cells with maize >= 0.3: {(df["maize_fraction"] >= 0.3).sum()}')
print(f'Cells with maize >= 0.5: {(df["maize_fraction"] >= 0.5).sum()}')

print(f'\nLabel categories:')
print(f'  STRONG_POSITIVE: {(df["label_category"] == "STRONG_POSITIVE").sum()}')
print(f'  WEAK_POSITIVE: {(df["label_category"] == "WEAK_POSITIVE").sum()}')
print(f'  STRONG_NEGATIVE: {(df["label_category"] == "STRONG_NEGATIVE").sum()}')
print(f'  UNKNOWN: {(df["label_category"] == "UNKNOWN").sum()}')

# Spatial distribution
print('\nSpatial distribution of maize-positive cells:')
maize_pos = df[df['maize_fraction'] > 0]
if len(maize_pos) > 0:
    print(f'  Row range: {maize_pos["row"].min()} - {maize_pos["row"].max()}')
    print(f'  Col range: {maize_pos["col"].min()} - {maize_pos["col"].max()}')
    
    # Elevation zones (rough)
    print(f'  Cells in rows 0-100 (north): {((maize_pos["row"] >= 0) & (maize_pos["row"] < 100)).sum()}')
    print(f'  Cells in rows 100-200 (central): {((maize_pos["row"] >= 100) & (maize_pos["row"] < 200)).sum()}')
    print(f'  Cells in rows 200-300 (south-central): {((maize_pos["row"] >= 200) & (maize_pos["row"] < 300)).sum()}')
    print(f'  Cells in rows 300-400 (south): {((maize_pos["row"] >= 300) & (maize_pos["row"] < 400)).sum()}')
    print(f'  Cells in rows 400-526 (far south): {((maize_pos["row"] >= 400) & (maize_pos["row"] < 526)).sum()}')

# ============================================================
# Step 13: District statistics cross-check
# ============================================================
print('\n' + '='*60)
print('STEP 13: DISTRICT STATISTICS CROSS-CHECK')
print('='*60)

# Load verified crop statistics
stats_path = f'{proj}/data/raw/crop_statistics/coimbatore_crop_statistics_verified.csv'
stats_df = pd.read_csv(stats_path)
print(f'\nLoaded crop statistics: {len(stats_df)} crops')

# Find maize in stats
maize_stats = stats_df[stats_df['crop'].str.lower().str.contains('maize')]
print(f'\nMaize statistics:')
print(maize_stats)

# Get official maize area
if len(maize_stats) > 0:
    official_area_ha = maize_stats['area_hectares'].values[0]
    print(f'\nOfficial maize area: {official_area_ha} hectares')
    
    # Calculate WorldCereal-derived maize area
    # Each 250m cell = 250m * 250m = 62,500 m² = 6.25 hectares
    cell_area_ha = 6.25
    
    # Method 1: Count cells with maize > 0
    maize_cells = (df['maize_fraction'] > 0).sum()
    area_method1 = maize_cells * cell_area_ha
    
    # Method 2: Sum of maize fractions * cell area
    area_method2 = df['maize_fraction'].sum() * cell_area_ha
    
    # Method 3: Count cells with maize >= 0.1 (stronger signal)
    maize_strong_cells = (df['maize_fraction'] >= 0.1).sum()
    area_method3 = maize_strong_cells * cell_area_ha
    
    print(f'\nWorldCereal-derived maize area estimates:')
    print(f'  Method 1 (any maize > 0): {maize_cells} cells = {area_method1:.1f} ha')
    print(f'  Method 2 (sum of fractions): {area_method2:.1f} ha')
    print(f'  Method 3 (maize >= 0.1): {maize_strong_cells} cells = {area_method3:.1f} ha')
    
    print(f'\nComparison with official {official_area_ha} ha:')
    print(f'  Method 1: {area_method1:.1f} ha ({100*(area_method1-official_area_ha)/official_area_ha:+.1f}%)')
    print(f'  Method 2: {area_method2:.1f} ha ({100*(area_method2-official_area_ha)/official_area_ha:+.1f}%)')
    print(f'  Method 3: {area_method3:.1f} ha ({100*(area_method3-official_area_ha)/official_area_ha:+.1f}%)')
    
    print(f'\nPossible reasons for differences:')
    print(f'  - Different year: WorldCereal=2021, Official=2024-25')
    print(f'  - Season mismatch: WorldCereal=second season, Official=annual')
    print(f'  - Classification accuracy at 10m vs district-level statistics')
    print(f'  - Boundary differences')
    print(f'  - Multiple cropping within the year')
else:
    print('Maize statistics not found in verified data')
    official_area_ha = None

# Save cross-check results
crosscheck = {
    'official_maize_area_ha': official_area_ha,
    'worldcereal_method1_cells': int(maize_cells) if len(maize_stats) > 0 else None,
    'worldcereal_method1_ha': float(area_method1) if len(maize_stats) > 0 else None,
    'worldcereal_method2_ha': float(area_method2) if len(maize_stats) > 0 else None,
    'worldcereal_method3_cells': int(maize_strong_cells) if len(maize_stats) > 0 else None,
    'worldcereal_method3_ha': float(area_method3) if len(maize_stats) > 0 else None,
    'difference_method1_pct': float(100*(area_method1-official_area_ha)/official_area_ha) if len(maize_stats) > 0 and official_area_ha else None,
    'year_mismatch': 'WorldCereal=2021, Official=2024-25',
    'season_mismatch': 'WorldCereal=tc-maize-second, Official=annual'
}

crosscheck_path = f'{labels_dir}/maize/maize_area_crosscheck.json'
with open(crosscheck_path, 'w') as f:
    json.dump(crosscheck, f, indent=2)
print(f'\nSaved cross-check: {crosscheck_path}')
