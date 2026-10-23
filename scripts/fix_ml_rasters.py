"""Fix ML evidence rasters — regenerate with correct dimensions"""
import pandas as pd
import numpy as np
import pickle, json, sys, warnings
from pathlib import Path
import rasterio

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

PROJ = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore')
ML_DIR = PROJ / 'data' / 'processed' / 'ml'
OUT_RASTER_DIR = PROJ / 'data' / 'processed' / 'predictions' / 'maize'
MODEL_DIR = PROJ / 'models' / 'maize'

# Reference grid
ref_path = str(PROJ / 'data' / 'processed' / 'rainfall' / 'rainfall_annual_mean_250m.tif')
with rasterio.open(ref_path) as src:
    ref_crs = src.crs
    ref_transform = src.transform
    ref_height = src.height  # 281
    ref_width = src.width    # 526
    ref_bounds = src.bounds

print('Reference grid: %dx%d (height x width)' % (ref_height, ref_width))
print('Bounds: %s' % str(ref_bounds))
print('Transform: %s' % str(ref_transform))

H = ref_height  # 281
W = ref_width   # 526

# Load model
with open(MODEL_DIR / 'maize_ml_model.pkl', 'rb') as f:
    final_model = pickle.load(f)
with open(MODEL_DIR / 'feature_list.json', 'r') as f:
    PREDICTORS = json.load(f)

# Load data
df_feat = pd.read_parquet(PROJ / 'data' / 'processed' / 'features' / 'spatial_features_250m.parquet')
df_label = pd.read_parquet(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_label_evidence.parquet')
df = pd.merge(df_feat, df_label[['cell_id', 'maize_fraction', 'temporary_crop_fraction',
                                   'active_cropland_fraction']], on='cell_id', how='inner')

# Load temperature
temp_dir = PROJ / 'data' / 'processed' / 'climate' / 'temperature'
TEMPERATURE_FILES = {
    'temp_annual_mean': 'temperature_mean_annual_250m.tif',
    'temp_min_climatology': 'temperature_min_climatology_250m.tif',
    'temp_max_climatology': 'temperature_max_climatology_250m.tif',
    'temp_jan': 'temperature_tavg_jan_250m.tif',
    'temp_feb': 'temperature_tavg_feb_250m.tif',
    'temp_mar': 'temperature_tavg_mar_250m.tif',
    'temp_apr': 'temperature_tavg_apr_250m.tif',
    'temp_may': 'temperature_tavg_may_250m.tif',
    'temp_jun': 'temperature_tavg_jun_250m.tif',
    'temp_jul': 'temperature_tavg_jul_250m.tif',
    'temp_aug': 'temperature_tavg_aug_250m.tif',
    'temp_sep': 'temperature_tavg_sep_250m.tif',
    'temp_oct': 'temperature_tavg_oct_250m.tif',
    'temp_nov': 'temperature_tavg_nov_250m.tif',
    'temp_dec': 'temperature_tavg_dec_250m.tif',
}

def sample_raster_to_cells(raster_path, df_xy):
    vals = np.full(len(df_xy), np.nan, dtype=np.float32)
    with rasterio.open(raster_path) as src:
        for i, (x, y) in enumerate(zip(df_xy['x_utm'].values, df_xy['y_utm'].values)):
            try:
                row, col = src.index(x, y)
                if 0 <= row < src.height and 0 <= col < src.width:
                    v = src.read(1)[row, col]
                    if v != src.nodata and np.isfinite(v):
                        vals[i] = v
            except:
                pass
    return vals

df_xy = df[['cell_id', 'x_utm', 'y_utm']].copy()
for temp_name, temp_file in TEMPERATURE_FILES.items():
    fpath = temp_dir / temp_file
    if fpath.exists():
        df[temp_name] = sample_raster_to_cells(str(fpath), df_xy)

# Convert -9999 to NaN
for col in PREDICTORS:
    if col in df.columns:
        df.loc[df[col] == -9999, col] = np.nan

# Fill NaN with median
X_all = df[PREDICTORS].copy()
for col in PREDICTORS:
    med = X_all[col].median()
    X_all[col] = X_all[col].fillna(med)

# Predict
all_preds = np.clip(final_model.predict(X_all), 0, 1)
df['ml_maize_evidence'] = all_preds

# Recompute row/col from cell_id using correct grid dimensions
# cell_id = row * W + col  where W = 526 (number of columns)
df['row'] = df['cell_id'] // W
df['col'] = df['cell_id'] % W

print('Grid mapping check:')
print('  Row range: %d - %d (expected 0 - %d)' % (df['row'].min(), df['row'].max(), H-1))
print('  Col range: %d - %d (expected 0 - %d)' % (df['col'].min(), df['col'].max(), W-1))
print('  Valid rows: %d' % ((df['row'] >= 0) & (df['row'] < H)).sum())
print('  Valid cols: %d' % ((df['col'] >= 0) & (df['col'] < W)).sum())

def save_raster_fixed(predictions, cell_ids, rows, cols, output_path, nodata=-9999):
    """Save predictions with correct grid dimensions."""
    grid = np.full((H, W), nodata, dtype=np.float32)  # (height=281, width=526)

    valid = (rows < H) & (cols < W) & (rows >= 0) & (cols >= 0)
    grid[rows[valid], cols[valid]] = predictions[valid]

    profile = {
        'driver': 'GTiff',
        'dtype': 'float32',
        'width': W,   # 526
        'height': H,  # 281
        'count': 1,
        'crs': ref_crs,
        'transform': ref_transform,
        'nodata': nodata,
    }
    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(grid, 1)
    print('  Saved: %s (shape=%dx%d)' % (output_path, H, W))

print('\nSaving fixed rasters...')

# 1. Full environmental evidence
save_raster_fixed(
    df['ml_maize_evidence'].values,
    df['cell_id'].values,
    df['row'].values,
    df['col'].values,
    str(OUT_RASTER_DIR / 'maize_ml_environmental_evidence_250m.tif')
)

# 2. Agricultural-masked
is_agri = (df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05)
agri_evidence = df['ml_maize_evidence'].values.copy()
agri_evidence[~is_agri.values] = -9999
save_raster_fixed(
    agri_evidence,
    df['cell_id'].values,
    df['row'].values,
    df['col'].values,
    str(OUT_RASTER_DIR / 'maize_ml_evidence_agricultural_masked_250m.tif')
)

# 3. CV stability (recompute)
block_size = 5000
df['block_x'] = (df['x_utm'] / block_size).astype(int)
df['block_y'] = (df['y_utm'] / block_size).astype(int)
df['spatial_block_id'] = df['block_x'].astype(str) + '_' + df['block_y'].astype(str)

unique_blocks = df['spatial_block_id'].unique()
n_folds = 5
block_fold_map = {blk: i % n_folds for i, blk in enumerate(sorted(unique_blocks))}
df['fold'] = df['spatial_block_id'].map(block_fold_map)

# Recompute CV predictions
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

fold_preds_all = []
for f in range(n_folds):
    test_mask = df['fold'].values == f
    train_mask = ~test_mask

    X_tr = X_all.iloc[train_mask]
    X_te = X_all.iloc[test_mask]
    y_tr = df['ml_maize_evidence'].values[train_mask]

    model_cv = HistGradientBoostingRegressor(
        max_iter=300, max_depth=6, learning_rate=0.05,
        min_samples_leaf=20, l2_regularization=1.0, random_state=42
    )
    model_cv.fit(X_tr, y_tr)
    preds = np.clip(model_cv.predict(X_te), 0, 1)

    fold_pred_df = pd.DataFrame({
        'fold': f,
        'idx': np.where(test_mask)[0],
        'pred': preds
    })
    fold_preds_all.append(fold_pred_df)

fold_preds_df = pd.concat(fold_preds_all, ignore_index=True)
cell_cv = fold_preds_df.groupby('idx').agg(
    cv_mean=('pred', 'mean'),
    cv_std=('pred', 'std')
).reset_index()

cv_std_full = np.zeros(len(df))
cv_mean_full = df['ml_maize_evidence'].values.copy()
cv_std_full[cell_cv['idx'].values] = cell_cv['cv_std'].values

save_raster_fixed(
    cv_std_full,
    df['cell_id'].values,
    df['row'].values,
    df['col'].values,
    str(OUT_RASTER_DIR / 'maize_ml_cv_std_250m.tif')
)

save_raster_fixed(
    cv_mean_full,
    df['cell_id'].values,
    df['row'].values,
    df['col'].values,
    str(OUT_RASTER_DIR / 'maize_ml_cv_mean_250m.tif')
)

# Verify alignment
print('\n--- Alignment Verification ---')
for fpath in [
    str(OUT_RASTER_DIR / 'maize_ml_environmental_evidence_250m.tif'),
    str(OUT_RASTER_DIR / 'maize_ml_evidence_agricultural_masked_250m.tif'),
    str(OUT_RASTER_DIR / 'maize_ml_cv_std_250m.tif'),
    str(OUT_RASTER_DIR / 'maize_ml_cv_mean_250m.tif'),
]:
    with rasterio.open(fpath) as src:
        print('%s: width=%d height=%d CRS=%s' % (
            fpath.split('\\')[-1], src.width, src.height, src.crs))
        assert src.width == 526 and src.height == 281, 'DIMENSION MISMATCH!'
        assert str(src.crs) == 'EPSG:32643', 'CRS MISMATCH!'

print('\nAll rasters verified: 526x281, EPSG:32643')
print('DONE')
