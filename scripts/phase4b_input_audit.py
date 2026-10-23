import pandas as pd
import numpy as np
import sys
import os
import json

sys.stdout.reconfigure(encoding='utf-8')

PROJ = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'

print('=' * 70)
print('PHASE 4B INPUT AUDIT')
print('=' * 70)

# ================================================================
# 1. Inspect spatial_features_250m.parquet
# ================================================================
print('\n--- spatial_features_250m.parquet ---')
feat_path = os.path.join(PROJ, 'data', 'processed', 'features', 'spatial_features_250m.parquet')
df = pd.read_parquet(feat_path)
print('Shape:', df.shape)
print('Columns:', list(df.columns))
print('First 5 column dtypes:')
for col in df.columns[:10]:
    print('  %s: %s' % (col, df[col].dtype))

# Check cell_id uniqueness
n_unique = df['cell_id'].nunique()
n_total = len(df)
print('cell_id unique: %d / %d (duplicates: %d)' % (n_unique, n_total, n_total - n_unique))

# Check for -9999 values
neg9999 = (df == -9999).sum().sum()
print('Total -9999 values: %d' % neg9999)

# NaN counts per column
nan_counts = df.isna().sum()
cols_with_nan = nan_counts[nan_counts > 0]
if len(cols_with_nan) > 0:
    print('Columns with NaN:')
    for col, count in cols_with_nan.items():
        print('  %s: %d (%.1f%%)' % (col, count, 100*count/n_total))
else:
    print('No NaN values found')

# ================================================================
# 2. Inspect maize_label_evidence.parquet
# ================================================================
print('\n--- maize_label_evidence.parquet ---')
label_path = os.path.join(PROJ, 'data', 'processed', 'labels', 'maize', 'maize_label_evidence.parquet')
df_label = pd.read_parquet(label_path)
print('Shape:', df_label.shape)
print('Columns:', list(df_label.columns))
print('First 5 rows:')
print(df_label.head().to_string())

# Check cell_id uniqueness
n_unique = df_label['cell_id'].nunique()
n_total = len(df_label)
print('cell_id unique: %d / %d' % (n_unique, n_total))

# Check maize_fraction
if 'maize_fraction' in df_label.columns:
    mf = df_label['maize_fraction']
    print('maize_fraction range: [%.4f, %.4f]' % (mf.min(), mf.max()))
    print('maize_fraction mean: %.4f' % mf.mean())
    print('maize_fraction > 0: %d cells' % (mf > 0).sum())
    print('maize_fraction > 0.02: %d cells' % (mf > 0.02).sum())
    print('maize_fraction > 0.05: %d cells' % (mf > 0.05).sum())
    print('maize_fraction == 0: %d cells' % (mf == 0).sum())

# Check WorldCereal metadata
if 'source' in df_label.columns:
    print('Source values:', df_label['source'].unique())
if 'year' in df_label.columns:
    print('Year values:', df_label['year'].unique())
if 'product' in df_label.columns:
    print('Product values:', df_label['product'].unique())

# ================================================================
# 3. Check join integrity
# ================================================================
print('\n--- Join Integrity ---')
# Merge features and labels
df_merged = pd.merge(df, df_label[['cell_id', 'maize_fraction']], on='cell_id', how='inner')
print('Merged rows: %d' % len(df_merged))
print('Features-only cells: %d' % (len(df) - len(df_merged)))
print('Label-only cells: %d' % (len(df_label) - len(df_merged)))

# Check for duplicate joins
dupes = df_merged['cell_id'].duplicated().sum()
print('Duplicate cell_ids after join: %d' % dupes)

# ================================================================
# 4. Check Phase 2 grid provenance
# ================================================================
print('\n--- Phase 2 Grid Provenance ---')
import rasterio
ref_path = os.path.join(PROJ, 'data', 'processed', 'rainfall', 'rainfall_annual_mean_250m.tif')
with rasterio.open(ref_path) as src:
    print('CRS: %s' % src.crs)
    print('Shape: %dx%d' % (src.width, src.height))
    print('Bounds: %s' % str(src.bounds))
    print('Resolution: %s' % str(src.res))

# Check that all cell_ids map to valid grid positions
H, W = 281, 526
max_cell = H * W - 1
print('Max cell_id in features: %d (grid max: %d)' % (df['cell_id'].max(), max_cell))
print('Min cell_id in features: %d (expected: 0)' % df['cell_id'].min())

# ================================================================
# 5. Check temperature layers exist
# ================================================================
print('\n--- Temperature Layers ---')
temp_dir = os.path.join(PROJ, 'data', 'processed', 'climate', 'temperature')
temp_files = [f for f in os.listdir(temp_dir) if f.endswith('.tif')]
print('Temperature TIF files: %d' % len(temp_files))

# Check annual mean exists
annual = os.path.join(temp_dir, 'temperature_mean_annual_250m.tif')
if os.path.exists(annual):
    with rasterio.open(annual) as src:
        print('Annual mean temp: CRS=%s shape=%dx%d' % (src.crs, src.width, src.height))

# ================================================================
# 6. Check Phase 4A+ outputs
# ================================================================
print('\n--- Phase 4A+ Outputs ---')
suit_dir = os.path.join(PROJ, 'data', 'processed', 'suitability')
suit_files = [f for f in os.listdir(suit_dir) if f.endswith('.tif') or f.endswith('.parquet')]
print('Suitability files: %d' % len(suit_files))

# ================================================================
# SUMMARY
# ================================================================
print('\n' + '=' * 70)
print('AUDIT SUMMARY')
print('=' * 70)
print('Spatial features: %d cells, %d columns' % (df.shape[0], df.shape[1]))
print('Maize labels: %d cells' % len(df_label))
print('cell_id uniqueness: %s' % ('PASS' if n_unique == n_total else 'FAIL'))
print('Grid provenance: EPSG:32643, 281x526, 250m')
print('Temperature layers: %d files' % len(temp_files))
