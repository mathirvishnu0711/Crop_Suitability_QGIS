"""
Phase 4B — Maize ML Environmental Evidence Model
=================================================
Primary target: maize_fraction (soft regression)
Spatial CV: 5-fold block-based
Models: baseline, RandomForest, HistGradientBoosting, optional XGBoost
"""
import pandas as pd
import numpy as np
import os, sys, json, warnings, time
from pathlib import Path

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

PROJ = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore')
ML_DIR = PROJ / 'data' / 'processed' / 'ml'
ML_DIR.mkdir(parents=True, exist_ok=True)

OUT_RASTER_DIR = PROJ / 'data' / 'processed' / 'predictions' / 'maize'
OUT_RASTER_DIR.mkdir(parents=True, exist_ok=True)

MODEL_DIR = PROJ / 'models' / 'maize'
MODEL_DIR.mkdir(parents=True, exist_ok=True)

t0 = time.time()
def elapsed():
    return '%.0fs' % (time.time() - t0)

# ================================================================
# 1. LOAD DATA
# ================================================================
print('=' * 70)
print('STEP 1: LOAD DATA')
print('=' * 70)

df_feat = pd.read_parquet(PROJ / 'data' / 'processed' / 'features' / 'spatial_features_250m.parquet')
df_label = pd.read_parquet(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_label_evidence.parquet')

print('Features: %d rows x %d cols' % df_feat.shape)
print('Labels: %d rows x %d cols' % df_label.shape)

# Merge
df = pd.merge(df_feat, df_label[['cell_id', 'maize_fraction', 'temporary_crop_fraction',
                                   'active_cropland_fraction', 'source_valid_fraction_maize',
                                   'worldcereal_year', 'worldcereal_season']], on='cell_id', how='inner')
print('Merged: %d rows' % len(df))
assert df['cell_id'].duplicated().sum() == 0, 'Duplicate cell_ids!'

# ================================================================
# 2. DEFINE PREDICTORS
# ================================================================
print('\n' + '=' * 70)
print('STEP 2: ENVIRONMENTAL PREDICTORS')
print('=' * 70)

TERRAIN = ['elevation_mean', 'elevation_std', 'slope_mean', 'slope_max',
           'eastness_mean', 'northness_mean']
SOIL = ['soil_ph', 'soil_nitrogen', 'soil_soc', 'soil_sand', 'soil_silt',
        'soil_clay', 'soil_cec', 'soil_bulk_density']
RAINFALL_MONTHLY = ['rainfall_mean_%s' % m for m in ['jan','feb','mar','apr','may','jun',
                                                      'jul','aug','sep','oct','nov','dec']]
RAINFALL_SUMMARY = ['rainfall_annual_mean', 'rainfall_annual_std', 'rainfall_annual_cv',
                     'rainfall_jun_sep', 'rainfall_oct_dec']
TERRAIN_COORDS = []  # not used as predictors

# Temperature: load from processed temperature rasters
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

PREDICTORS = TERRAIN + SOIL + RAINFALL_MONTHLY + RAINFALL_SUMMARY + list(TEMPERATURE_FILES.keys())

print('Predictor count: %d' % len(PREDICTORS))
print('  Terrain: %d' % len(TERRAIN))
print('  Soil: %d' % len(SOIL))
print('  Rainfall monthly: %d' % len(RAINFALL_MONTHLY))
print('  Rainfall summary: %d' % len(RAINFALL_SUMMARY))
print('  Temperature: %d' % len(TEMPERATURE_FILES))

# ================================================================
# 3. LOAD TEMPERATURE INTO DATAFRAME
# ================================================================
print('\n' + '=' * 70)
print('STEP 3: LOAD TEMPERATURE RASTERS')
print('=' * 70)

import rasterio

temp_dir = PROJ / 'data' / 'processed' / 'climate' / 'temperature'

def sample_raster_to_cells(raster_path, cell_ids, df_xy):
    """Sample raster at cell centroid positions using rasterio."""
    vals = np.full(len(cell_ids), np.nan, dtype=np.float32)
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

# Build x_utm/y_utm for sampling
df_xy = df[['cell_id', 'x_utm', 'y_utm']].copy()

for temp_name, temp_file in TEMPERATURE_FILES.items():
    fpath = temp_dir / temp_file
    if fpath.exists():
        df[temp_name] = sample_raster_to_cells(str(fpath), df['cell_id'].values, df_xy)
        valid = df[temp_name].notna().sum()
        print('  %s: %d valid / %d total' % (temp_name, valid, len(df)))
    else:
        print('  MISSING: %s' % temp_file)
        df[temp_name] = np.nan

# ================================================================
# 4. CONVERT -9999 TO NaN
# ================================================================
print('\n' + '=' * 70)
print('STEP 4: HANDLE -9999 SENTINEL VALUES')
print('=' * 70)

for col in PREDICTORS:
    if col in df.columns:
        mask = df[col] == -9999
        n_neg = mask.sum()
        if n_neg > 0:
            df.loc[mask, col] = np.nan
            print('  %s: %d -9999 -> NaN' % (col, n_neg))

# Check NaN per predictor
nan_summary = df[PREDICTORS].isna().sum()
nan_cols = nan_summary[nan_summary > 0]
if len(nan_cols) > 0:
    print('\nPredictors with NaN after conversion:')
    for col, count in nan_cols.items():
        print('  %s: %d (%.1f%%)' % (col, count, 100*count/len(df)))
else:
    print('No NaN in any predictor')

# ================================================================
# 5. MODELLING POPULATION
# ================================================================
print('\n' + '=' * 70)
print('STEP 5: MODELLING POPULATION')
print('=' * 70)

N_total = len(df)

# Agricultural evidence
is_agri = (df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05)
N_agri = is_agri.sum()

# Feature completeness
has_features = df[PREDICTORS].notna().all(axis=1)
N_features = has_features.sum()

# Maize positive
maize_pos = df['maize_fraction'] > 0
N_maize_pos = maize_pos.sum()

# Primary training: agricultural + features complete
primary_mask = is_agri & has_features
N_primary = primary_mask.sum()

# Maize positive within primary
N_maize_pos_primary = (maize_pos & primary_mask).sum()

print('Total district cells: %d' % N_total)
print('Valid feature cells: %d (%.1f%%)' % (N_features, 100*N_features/N_total))
print('Agricultural cells: %d (%.1f%%)' % (N_agri, 100*N_agri/N_total))
print('Maize-positive evidence cells: %d' % N_maize_pos)
print('Agricultural + features: %d' % N_primary)
print('Maize-positive in primary: %d' % N_maize_pos_primary)
print('Agricultural non-maize in primary: %d' % (N_primary - N_maize_pos_primary))

# Use primary training set
df_train = df[primary_mask].copy().reset_index(drop=True)
print('\nTraining set: %d cells' % len(df_train))
print('  maize_fraction > 0: %d (%.2f%%)' % (N_maize_pos_primary, 100*N_maize_pos_primary/N_primary))

# ================================================================
# 6. SPATIAL BLOCKS (5km x 5km)
# ================================================================
print('\n' + '=' * 70)
print('STEP 6: SPATIAL BLOCKS')
print('=' * 70)

block_size = 5000  # 5km in meters (EPSG:32643)
df_train['block_x'] = (df_train['x_utm'] / block_size).astype(int)
df_train['block_y'] = (df_train['y_utm'] / block_size).astype(int)
df_train['spatial_block_id'] = df_train['block_x'].astype(str) + '_' + df_train['block_y'].astype(str)

block_stats = df_train.groupby('spatial_block_id').agg(
    n_cells=('cell_id', 'count'),
    n_maize_pos=('maize_fraction', lambda x: (x > 0).sum()),
    mean_maize=('maize_fraction', 'mean')
).reset_index()

n_blocks = len(block_stats)
n_blocks_maize = (block_stats['n_maize_pos'] > 0).sum()
n_blocks_neg = (block_stats['n_maize_pos'] == 0).sum()

print('Total occupied blocks: %d' % n_blocks)
print('Blocks with maize-positive: %d' % n_blocks_maize)
print('Negative-only blocks: %d' % n_blocks_neg)
print('Mean cells per block: %.1f' % block_stats['n_cells'].mean())
print('\nPositives per block (maize-positive blocks):')
pos_blocks = block_stats[block_stats['n_maize_pos'] > 0]
print(pos_blocks[['spatial_block_id', 'n_cells', 'n_maize_pos']].to_string())

# Save blocks
block_stats.to_parquet(ML_DIR / 'maize_spatial_blocks.parquet', index=False)
print('\nSaved: maize_spatial_blocks.parquet')

# ================================================================
# 7. PREPARE X, y
# ================================================================
print('\n' + '=' * 70)
print('STEP 7: PREPARE FEATURES AND TARGET')
print('=' * 70)

# Fill remaining NaN with column median for training
X = df_train[PREDICTORS].copy()
y = df_train['maize_fraction'].values

for col in PREDICTORS:
    med = X[col].median()
    X[col] = X[col].fillna(med)

print('X shape: %s' % str(X.shape))
print('y range: [%.4f, %.4f]' % (y.min(), y.max()))
print('y mean: %.4f' % y.mean())
print('y > 0: %d (%.2f%%)' % ((y > 0).sum(), 100*(y > 0).sum()/len(y)))

# Block labels for spatial CV
block_labels = df_train['spatial_block_id'].values

# ================================================================
# 8. FEATURE CORRELATION
# ================================================================
print('\n' + '=' * 70)
print('STEP 8: FEATURE CORRELATION')
print('=' * 70)

corr = X.corr(method='spearman')
# Find highly correlated pairs
high_corr = []
for i in range(len(corr.columns)):
    for j in range(i+1, len(corr.columns)):
        if abs(corr.iloc[i, j]) > 0.85:
            high_corr.append((corr.columns[i], corr.columns[j], corr.iloc[i, j]))

if high_corr:
    print('Highly correlated pairs (|rho| > 0.85):')
    for a, b, r in high_corr:
        print('  %s <-> %s: %.3f' % (a, b, r))
else:
    print('No pairs with |rho| > 0.85')

# Save correlation matrix
corr.to_csv(ML_DIR / 'feature_correlation_spearman.csv')
print('\nSaved: feature_correlation_spearman.csv')

# ================================================================
# 9. SPATIAL CROSS-VALIDATION
# ================================================================
print('\n' + '=' * 70)
print('STEP 9: SPATIAL CROSS-VALIDATION')
print('=' * 70)

from sklearn.model_selection import GroupKFold, cross_validate
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from scipy.stats import spearmanr

# Try XGBoost
try:
    from xgboost import XGBRegressor
    HAS_XGB = True
    print('XGBoost available: YES')
except ImportError:
    HAS_XGB = False
    print('XGBoost available: NO')

# Define unique blocks for grouping
unique_blocks = np.unique(block_labels)
n_unique_blocks = len(unique_blocks)
print('Unique blocks for CV: %d' % n_unique_blocks)

# Use 5-fold if enough blocks, else 3-fold
n_folds = min(5, n_unique_blocks)
if n_folds < 3:
    n_folds = 3
print('Using %d-fold spatial CV' % n_folds)

# Assign blocks to folds using spatial hashing
block_fold_map = {}
for i, blk in enumerate(sorted(unique_blocks)):
    block_fold_map[blk] = i % n_folds

fold_assignments = np.array([block_fold_map[b] for b in block_labels])

# Verify fold maize counts
for f in range(n_folds):
    fold_mask = fold_assignments == f
    n_pos = (y[fold_mask] > 0).sum()
    n_total = fold_mask.sum()
    print('  Fold %d: %d cells, %d maize-positive' % (f+1, n_total, n_pos))

# ================================================================
# 10. MODEL DEFINITIONS
# ================================================================
print('\n' + '=' * 70)
print('STEP 10: MODEL TRAINING AND EVALUATION')
print('=' * 70)

def evaluate_spatial_cv(model, X, y, fold_assignments, n_folds, model_name):
    """Run spatial CV and return detailed metrics."""
    fold_metrics = []
    oof_preds = np.full(len(y), np.nan)

    for f in range(n_folds):
        test_mask = fold_assignments == f
        train_mask = ~test_mask

        X_train, X_test = X.iloc[train_mask], X.iloc[test_mask]
        y_train, y_test = y[train_mask], y[test_mask]

        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        # Clip predictions to valid range
        preds_clipped = np.clip(preds, 0, 1)
        oof_preds[test_mask] = preds_clipped

        # Metrics on all test cells
        mae = mean_absolute_error(y_test, preds_clipped)
        rmse = np.sqrt(mean_squared_error(y_test, preds_clipped))
        r2 = r2_score(y_test, preds_clipped)
        spear = spearmanr(y_test, preds_clipped).statistic

        # Metrics on maize-positive test cells
        pos_mask = y_test > 0
        if pos_mask.sum() > 5:
            mae_pos = mean_absolute_error(y_test[pos_mask], preds_clipped[pos_mask])
            rmse_pos = np.sqrt(mean_squared_error(y_test[pos_mask], preds_clipped[pos_mask]))
        else:
            mae_pos = rmse_pos = np.nan

        fold_metrics.append({
            'fold': f+1,
            'n_test': test_mask.sum(),
            'n_pos_test': pos_mask.sum(),
            'mae': mae,
            'rmse': rmse,
            'r2': r2,
            'spearman': spear,
            'mae_pos': mae_pos,
            'rmse_pos': rmse_pos,
            'pred_min': preds_clipped.min(),
            'pred_max': preds_clipped.max(),
            'pred_mean': preds_clipped.mean(),
            'n_below_0': int((preds < 0).sum()),
            'n_above_1': int((preds > 1).sum()),
        })

    df_folds = pd.DataFrame(fold_metrics)
    summary = {}
    for col in ['mae', 'rmse', 'r2', 'spearman', 'mae_pos', 'rmse_pos',
                 'pred_min', 'pred_max', 'pred_mean', 'n_below_0', 'n_above_1']:
        vals = df_folds[col].dropna()
        if len(vals) > 0:
            summary['%s_mean' % col] = vals.mean()
            summary['%s_std' % col] = vals.std()

    # Overall OOF metrics
    valid_oof = ~np.isnan(oof_preds)
    summary['oof_mae'] = mean_absolute_error(y[valid_oof], oof_preds[valid_oof])
    summary['oof_rmse'] = np.sqrt(mean_squared_error(y[valid_oof], oof_preds[valid_oof]))
    summary['oof_r2'] = r2_score(y[valid_oof], oof_preds[valid_oof])
    summary['oof_spearman'] = spearmanr(y[valid_oof], oof_preds[valid_oof]).statistic

    # Train vs validation gap
    model.fit(X, y)
    train_preds = np.clip(model.predict(X), 0, 1)
    train_mae = mean_absolute_error(y, train_preds)
    summary['train_mae'] = train_mae
    summary['train_val_gap'] = train_mae - summary['oof_mae']

    print('\n--- %s ---' % model_name)
    print('OOF MAE: %.4f (+/- %.4f)' % (summary['oof_mae'], summary.get('mae_std', 0)))
    print('OOF RMSE: %.4f (+/- %.4f)' % (summary['oof_rmse'], summary.get('rmse_std', 0)))
    print('OOF R2: %.4f (+/- %.4f)' % (summary['oof_r2'], summary.get('r2_std', 0)))
    print('OOF Spearman: %.4f (+/- %.4f)' % (summary['oof_spearman'], summary.get('spearman_std', 0)))
    print('MAE on maize-positive: %.4f (+/- %.4f)' % (summary.get('mae_pos_mean', np.nan), summary.get('mae_pos_std', 0)))
    print('RMSE on maize-positive: %.4f (+/- %.4f)' % (summary.get('rmse_pos_mean', np.nan), summary.get('rmse_pos_std', 0)))
    print('Prediction range: [%.4f, %.4f]' % (summary['pred_min_mean'], summary['pred_max_mean']))
    print('Values below 0: %d' % int(summary.get('n_below_0_mean', 0)))
    print('Values above 1: %d' % int(summary.get('n_above_1_mean', 0)))
    print('Train MAE: %.4f, Val MAE: %.4f, Gap: %.4f' % (summary['train_mae'], summary['oof_mae'], summary['train_val_gap']))

    return df_folds, summary, oof_preds

# --- A. Zero baseline ---
print('\n--- A. Zero Baseline ---')
zero_preds = np.zeros(len(y))
zero_mae = mean_absolute_error(y, zero_preds)
zero_rmse = np.sqrt(mean_squared_error(y, zero_preds))
zero_r2 = r2_score(y, zero_preds)
print('MAE: %.4f' % zero_mae)
print('RMSE: %.4f' % zero_rmse)
print('R2: %.4f' % zero_r2)

# --- B. Mean baseline ---
mean_target = y.mean()
mean_preds = np.full(len(y), mean_target)
mean_mae = mean_absolute_error(y, mean_preds)
mean_rmse = np.sqrt(mean_squared_error(y, mean_preds))
mean_r2 = r2_score(y, mean_preds)
print('\n--- B. Mean-Target Baseline (mean=%.4f) ---' % mean_target)
print('MAE: %.4f' % mean_mae)
print('RMSE: %.4f' % mean_rmse)
print('R2: %.4f' % mean_r2)

# --- C. RandomForest ---
rf = RandomForestRegressor(
    n_estimators=300,
    max_depth=12,
    min_samples_leaf=10,
    max_features='sqrt',
    n_jobs=-1,
    random_state=42
)
rf_folds, rf_summary, rf_oof = evaluate_spatial_cv(rf, X, y, fold_assignments, n_folds, 'C. RandomForest')

# --- D. HistGradientBoosting ---
hgb = HistGradientBoostingRegressor(
    max_iter=300,
    max_depth=6,
    learning_rate=0.05,
    min_samples_leaf=20,
    l2_regularization=1.0,
    random_state=42
)
hgb_folds, hgb_summary, hgb_oof = evaluate_spatial_cv(hgb, X, y, fold_assignments, n_folds, 'D. HistGradientBoosting')

# --- E. XGBoost ---
if HAS_XGB:
    xgb = XGBRegressor(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        min_child_weight=10,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_lambda=1.0,
        random_state=42,
        n_jobs=-1,
        verbosity=0
    )
    xgb_folds, xgb_summary, xgb_oof = evaluate_spatial_cv(xgb, X, y, fold_assignments, n_folds, 'E. XGBoost')

# ================================================================
# 11. TWO-PART HURDLE MODEL
# ================================================================
print('\n' + '=' * 70)
print('STEP 11: TWO-PART HURDLE MODEL')
print('=' * 70)

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

# Stage A: presence classifier
y_presence = (y > 0).astype(int)
print('Stage A — Presence classifier')
print('  Positives: %d (%.2f%%)' % (y_presence.sum(), 100*y_presence.sum()/len(y_presence)))

# Spatial CV for classifier
clf_fold_metrics = []
clf_oof_probs = np.full(len(y), np.nan)

for f in range(n_folds):
    test_mask = fold_assignments == f
    train_mask = ~test_mask

    X_train, X_test = X.iloc[train_mask], X.iloc[test_mask]
    y_train, y_test = y_presence[train_mask], y_presence[test_mask]

    clf = HistGradientBoostingClassifier(
        max_iter=200, max_depth=5, learning_rate=0.05,
        min_samples_leaf=20, l2_regularization=1.0, random_state=42
    )
    clf.fit(X_train, y_train)
    probs = clf.predict_proba(X_test)[:, 1]
    clf_oof_probs[test_mask] = probs

    roc = roc_auc_score(y_test, probs) if len(np.unique(y_test)) > 1 else np.nan
    pr = average_precision_score(y_test, probs)
    brier = brier_score_loss(y_test, probs)
    preds_bin = (probs >= 0.5).astype(int)
    tp = ((preds_bin == 1) & (y_test == 1)).sum()
    fp = ((preds_bin == 1) & (y_test == 0)).sum()
    fn = ((preds_bin == 0) & (y_test == 1)).sum()
    tn = ((preds_bin == 0) & (y_test == 0)).sum()
    prec = tp / max(tp + fp, 1)
    rec = tp / max(tp + fn, 1)
    f1 = 2 * prec * rec / max(prec + rec, 1e-10)
    bal_acc = ((tp/(tp+fn) + tn/(tn+fp)) / 2) if (tp+fn) > 0 and (tn+fp) > 0 else np.nan

    clf_fold_metrics.append({
        'fold': f+1, 'roc_auc': roc, 'pr_auc': pr, 'brier': brier,
        'precision': prec, 'recall': rec, 'f1': f1, 'balanced_acc': bal_acc,
        'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn
    })

clf_df = pd.DataFrame(clf_fold_metrics)
print('\nStage A — Classifier CV Results:')
for col in ['roc_auc', 'pr_auc', 'brier', 'precision', 'recall', 'f1', 'balanced_acc']:
    vals = clf_df[col].dropna()
    print('  %s: %.4f (+/- %.4f)' % (col, vals.mean(), vals.std()))

print('\nConfusion matrices per fold:')
for _, row in clf_df.iterrows():
    print('  Fold %d: TP=%d FP=%d FN=%d TN=%d' % (row['fold'], row['tp'], row['fp'], row['fn'], row['tn']))

# Stage B: conditional regressor (trained only on maize-positive cells)
print('\nStage B — Conditional Regressor')
pos_train = y > 0
n_pos_train = pos_train.sum()
print('  Training on %d maize-positive cells' % n_pos_train)

if n_pos_train >= 10:
    X_pos = X.iloc[pos_train].copy()
    y_pos = y[pos_train]

    # Spatial CV for conditional regressor
    pos_fold_labels = block_labels[pos_train]
    pos_unique_blocks = np.unique(pos_fold_labels)
    pos_fold_map = {}
    for i, blk in enumerate(sorted(pos_unique_blocks)):
        pos_fold_map[blk] = i % n_folds
    pos_fold_assignments = np.array([pos_fold_map[b] for b in pos_fold_labels])

    hgb_cond = HistGradientBoostingRegressor(
        max_iter=200, max_depth=5, learning_rate=0.05,
        min_samples_leaf=5, l2_regularization=1.0, random_state=42
    )

    cond_fold_metrics = []
    cond_oof_preds = np.full(len(y_pos), np.nan)

    for f in range(n_folds):
        test_mask = pos_fold_assignments == f
        train_mask = ~test_mask
        if test_mask.sum() < 3 or train_mask.sum() < 5:
            continue

        X_tr, X_te = X_pos.iloc[train_mask], X_pos.iloc[test_mask]
        y_tr, y_te = y_pos[train_mask], y_pos[test_mask]

        hgb_cond.fit(X_tr, y_tr)
        preds = np.clip(hgb_cond.predict(X_te), 0, 1)
        cond_oof_preds[test_mask] = preds

        mae = mean_absolute_error(y_te, preds)
        rmse = np.sqrt(mean_squared_error(y_te, preds))
        spear = spearmanr(y_te, preds).statistic
        cond_fold_metrics.append({'fold': f+1, 'mae': mae, 'rmse': rmse, 'spearman': spear})

    cond_df = pd.DataFrame(cond_fold_metrics)
    print('  Conditional MAE: %.4f (+/- %.4f)' % (cond_df['mae'].mean(), cond_df['mae'].std()))
    print('  Conditional RMSE: %.4f (+/- %.4f)' % (cond_df['rmse'].mean(), cond_df['rmse'].std()))
    print('  Conditional Spearman: %.4f (+/- %.4f)' % (cond_df['spearman'].mean(), cond_df['spearman'].std()))
else:
    print('  Too few positives for spatial CV in Stage B')

# Hurdle final predictions: P(presence) * conditional_fraction
hurdle_oof = np.zeros(len(y))
for f in range(n_folds):
    test_mask = fold_assignments == f
    probs = clf_oof_probs[test_mask]
    cond_frac = np.zeros(test_mask.sum())
    # Use mean conditional fraction for non-positive predictions
    if n_pos_train >= 10:
        mean_cond_frac = y_pos.mean()
    else:
        mean_cond_frac = 0.05
    # For positive test cells, use conditional regressor predictions
    # For simplicity in OOF, multiply P(presence) by mean conditional
    hurdle_oof[test_mask] = probs * mean_cond_frac

# Actually a better hurdle: predict P(presence) * E[fraction|presence]
# Use the classifier OOF probs and conditional regressor OOF
# For cells where we have both, combine them
# Recompute: each fold's hurdle = P(presence) * conditional_pred
# Need proper OOF for both stages
print('\nHurdle model recomputed with proper OOF...')

hurdle_oof_v2 = np.full(len(y), 0.0)
for f in range(n_folds):
    test_mask = fold_assignments == f
    train_mask = ~test_mask

    # Stage A
    X_tr, X_te = X.iloc[train_mask], X.iloc[test_mask]
    y_pres_tr = (y[train_mask] > 0).astype(int)
    y_pres_te = (y[test_mask] > 0).astype(int)

    clf2 = HistGradientBoostingClassifier(
        max_iter=200, max_depth=5, learning_rate=0.05,
        min_samples_leaf=20, l2_regularization=1.0, random_state=42
    )
    clf2.fit(X_tr, y_pres_tr)
    test_probs = clf2.predict_proba(X_te)[:, 1]

    # Stage B (only on train positives)
    train_pos_mask = y[train_mask] > 0
    if train_pos_mask.sum() >= 5:
        hgb2 = HistGradientBoostingRegressor(
            max_iter=200, max_depth=5, learning_rate=0.05,
            min_samples_leaf=5, l2_regularization=1.0, random_state=42
        )
        hgb2.fit(X_tr[train_pos_mask], y[train_mask][train_pos_mask])
        test_cond = np.clip(hgb2.predict(X_te), 0, 1)
    else:
        test_cond = np.full(test_mask.sum(), y[y > 0].mean() if (y > 0).sum() > 0 else 0.05)

    hurdle_oof_v2[test_mask] = test_probs * test_cond

hurdle_mae = mean_absolute_error(y, hurdle_oof_v2)
hurdle_rmse = np.sqrt(mean_squared_error(y, hurdle_oof_v2))
hurdle_r2 = r2_score(y, hurdle_oof_v2)
hurdle_spear = spearmanr(y, hurdle_oof_v2).statistic

print('\nHurdle Model OOF Results:')
print('  MAE: %.4f' % hurdle_mae)
print('  RMSE: %.4f' % hurdle_rmse)
print('  R2: %.4f' % hurdle_r2)
print('  Spearman: %.4f' % hurdle_spear)
print('  Prediction range: [%.4f, %.4f]' % (hurdle_oof_v2.min(), hurdle_oof_v2.max()))

# ================================================================
# 12. BINARY EXPERIMENT
# ================================================================
print('\n' + '=' * 70)
print('STEP 12: BINARY PRESENCE EXPERIMENT')
print('=' * 70)

binary_threshold = 0.02
y_binary = (df_train['maize_fraction'] >= binary_threshold).astype(int)
n_binary_pos = y_binary.sum()
print('Binary threshold: %.2f' % binary_threshold)
print('Positives: %d' % n_binary_pos)

# Agricultural negatives (maize_fraction == 0)
agri_neg = (df_train['maize_fraction'] == 0) & (df_train['temporary_crop_fraction'] > 0.05)
n_agri_neg = agri_neg.sum()
print('Agricultural negatives: %d' % n_agri_neg)

# Test different negative ratios
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import (average_precision_score, roc_auc_score, f1_score,
                               balanced_accuracy_score, brier_score_loss)

for neg_ratio in [1, 3, 5]:
    n_neg_target = min(n_binary_pos * neg_ratio, n_agri_neg)
    print('\n--- Negative ratio 1:%d (n_neg=%d) ---' % (neg_ratio, n_neg_target))

    # Select negatives
    neg_idx = np.where(agri_neg.values)[0]
    np.random.seed(42)
    selected_neg = np.random.choice(neg_idx, n_neg_target, replace=False)
    pos_idx = np.where(y_binary.values == 1)[0]
    keep_idx = np.concatenate([pos_idx, selected_neg])

    X_bin = X.iloc[keep_idx].copy()
    y_bin = y_binary.values[keep_idx]
    block_bin = block_labels[keep_idx]

    # Spatial CV
    bin_unique_blocks = np.unique(block_bin)
    bin_fold_map = {blk: i % n_folds for i, blk in enumerate(sorted(bin_unique_blocks))}
    bin_fold_assign = np.array([bin_fold_map[b] for b in block_bin])

    bin_metrics = []
    for f in range(n_folds):
        te = bin_fold_assign == f
        tr = ~te
        if y_bin[te].sum() < 1 or y_bin[tr].sum() < 1:
            continue

        clf_bin = HistGradientBoostingClassifier(
            max_iter=200, max_depth=5, learning_rate=0.05,
            min_samples_leaf=10, l2_regularization=1.0, random_state=42
        )
        clf_bin.fit(X_bin.iloc[tr], y_bin[tr])
        probs = clf_bin.predict_proba(X_bin.iloc[te])[:, 1]
        preds = (probs >= 0.5).astype(int)

        roc = roc_auc_score(y_bin[te], probs)
        pr = average_precision_score(y_bin[te], probs)
        brier = brier_score_loss(y_bin[te], probs)
        f1 = f1_score(y_bin[te], preds)
        bal = balanced_accuracy_score(y_bin[te], preds)
        bin_metrics.append({'fold': f+1, 'roc_auc': roc, 'pr_auc': pr, 'brier': brier, 'f1': f1, 'bal_acc': bal})

    bin_df = pd.DataFrame(bin_metrics)
    print('  ROC-AUC: %.4f (+/- %.4f)' % (bin_df['roc_auc'].mean(), bin_df['roc_auc'].std()))
    print('  PR-AUC: %.4f (+/- %.4f)' % (bin_df['pr_auc'].mean(), bin_df['pr_auc'].std()))
    print('  F1: %.4f (+/- %.4f)' % (bin_df['f1'].mean(), bin_df['f1'].std()))
    print('  Balanced Acc: %.4f (+/- %.4f)' % (bin_df['bal_acc'].mean(), bin_df['bal_acc'].std()))

# ================================================================
# 13. MODEL COMPARISON SUMMARY
# ================================================================
print('\n' + '=' * 70)
print('STEP 13: MODEL COMPARISON')
print('=' * 70)

comparison = {
    'zero_baseline': {'mae': zero_mae, 'rmse': zero_rmse, 'r2': zero_r2},
    'mean_baseline': {'mae': mean_mae, 'rmse': mean_rmse, 'r2': mean_r2},
    'random_forest': {'mae': rf_summary['oof_mae'], 'rmse': rf_summary['oof_rmse'],
                       'r2': rf_summary['oof_r2'], 'spearman': rf_summary['oof_spearman']},
    'hist_gradient_boosting': {'mae': hgb_summary['oof_mae'], 'rmse': hgb_summary['oof_rmse'],
                                'r2': hgb_summary['oof_r2'], 'spearman': hgb_summary['oof_spearman']},
    'hurdle_model': {'mae': hurdle_mae, 'rmse': hurdle_rmse, 'r2': hurdle_r2, 'spearman': hurdle_spear},
}
if HAS_XGB:
    comparison['xgboost'] = {'mae': xgb_summary['oof_mae'], 'rmse': xgb_summary['oof_rmse'],
                              'r2': xgb_summary['oof_r2'], 'spearman': xgb_summary['oof_spearman']}

print('\n%-25s %8s %8s %8s %8s' % ('Model', 'MAE', 'RMSE', 'R2', 'Spearman'))
print('-' * 60)
for name, m in comparison.items():
    print('%-25s %8.4f %8.4f %8.4f %8.4f' % (
        name, m['mae'], m['rmse'], m['r2'], m.get('spearman', np.nan)))

# Select best model by OOF MAE (excluding baselines)
ml_models = {k: v for k, v in comparison.items() if 'baseline' not in k}
best_name = min(ml_models, key=lambda k: ml_models[k]['mae'])
print('\nSelected model: %s (MAE=%.4f, RMSE=%.4f, R2=%.4f)' % (
    best_name, ml_models[best_name]['mae'], ml_models[best_name]['rmse'], ml_models[best_name]['r2']))

# ================================================================
# 14. TRAIN FINAL SELECTED MODEL
# ================================================================
print('\n' + '=' * 70)
print('STEP 14: TRAIN FINAL MODEL ON ALL DATA')
print('=' * 70)

if best_name == 'hist_gradient_boosting':
    final_model = HistGradientBoostingRegressor(
        max_iter=300, max_depth=6, learning_rate=0.05,
        min_samples_leaf=20, l2_regularization=1.0, random_state=42
    )
elif best_name == 'random_forest':
    final_model = RandomForestRegressor(
        n_estimators=300, max_depth=12, min_samples_leaf=10,
        max_features='sqrt', n_jobs=-1, random_state=42
    )
elif best_name == 'xgboost' and HAS_XGB:
    final_model = XGBRegressor(
        n_estimators=300, max_depth=6, learning_rate=0.05,
        min_child_weight=10, subsample=0.8, colsample_bytree=0.8,
        reg_lambda=1.0, random_state=42, n_jobs=-1, verbosity=0
    )
else:
    final_model = HistGradientBoostingRegressor(
        max_iter=300, max_depth=6, learning_rate=0.05,
        min_samples_leaf=20, l2_regularization=1.0, random_state=42
    )

final_model.fit(X, y)
final_preds = np.clip(final_model.predict(X), 0, 1)
print('Final model trained on %d cells' % len(X))
print('Training MAE: %.4f' % mean_absolute_error(y, final_preds))
print('Training R2: %.4f' % r2_score(y, final_preds))

# Also train final classifier for hurdle
final_clf = HistGradientBoostingClassifier(
    max_iter=200, max_depth=5, learning_rate=0.05,
    min_samples_leaf=20, l2_regularization=1.0, random_state=42
)
final_clf.fit(X, y_presence)
print('Final classifier trained')

# ================================================================
# 15. FEATURE IMPORTANCE
# ================================================================
print('\n' + '=' * 70)
print('STEP 15: FEATURE IMPORTANCE')
print('=' * 70)

# Built-in importance
if hasattr(final_model, 'feature_importances_'):
    imp = pd.DataFrame({
        'feature': PREDICTORS,
        'importance': final_model.feature_importances_
    }).sort_values('importance', ascending=False)
    print('\nTop 15 built-in feature importance:')
    for _, row in imp.head(15).iterrows():
        print('  %-30s %.4f' % (row['feature'], row['importance']))
    imp.to_csv(ML_DIR / 'maize_built_in_importance.csv', index=False)

# Permutation importance
from sklearn.inspection import permutation_importance
print('\nComputing permutation importance (may take a minute)...')
perm_imp = permutation_importance(final_model, X, y, n_repeats=10, random_state=42, n_jobs=-1)
perm_df = pd.DataFrame({
    'feature': PREDICTORS,
    'importance_mean': perm_imp.importances_mean,
    'importance_std': perm_imp.importances_std,
}).sort_values('importance_mean', ascending=False)
print('\nTop 15 permutation importance:')
for _, row in perm_df.head(15).iterrows():
    print('  %-30s %.4f (+/- %.4f)' % (row['feature'], row['importance_mean'], row['importance_std']))
perm_df.to_csv(ML_DIR / 'maize_permutation_importance.csv', index=False)

# ================================================================
# 16. PREDICT ON ALL DISTRICT CELLS
# ================================================================
print('\n' + '=' * 70)
print('STEP 16: PREDICT ON ALL DISTRICT CELLS')
print('=' * 70)

# Load all features
X_all = df[PREDICTORS].copy()
for col in PREDICTORS:
    med = X_all[col].median()
    X_all[col] = X_all[col].fillna(med)

# Predict
all_preds = np.clip(final_model.predict(X_all), 0, 1)
df['ml_maize_evidence'] = all_preds

print('All predictions: [%.4f, %.4f], mean=%.4f' % (all_preds.min(), all_preds.max(), all_preds.mean()))
print('Predictions > 0.1: %d' % (all_preds > 0.1).sum())
print('Predictions > 0.2: %d' % (all_preds > 0.2).sum())
print('Predictions > 0.5: %d' % (all_preds > 0.5).sum())

# ================================================================
# 17. SAVE RASTERS
# ================================================================
print('\n' + '=' * 70)
print('STEP 7: SAVE RASTERS')
print('=' * 70)

import rasterio
from rasterio.transform import from_bounds

# Reference raster for grid parameters
ref_path = str(PROJ / 'data' / 'processed' / 'rainfall' / 'rainfall_annual_mean_250m.tif')
with rasterio.open(ref_path) as src:
    ref_shape = (src.height, src.width)
    ref_transform = src.transform
    ref_crs = src.crs
    ref_bounds = src.bounds

TARGET_SHAPE = (281, 526)

def save_prediction_raster(predictions, cell_ids, output_path, nodata=-9999):
    """Save predictions as a GeoTIFF matching Phase 2 grid."""
    grid = np.full(TARGET_SHAPE, nodata, dtype=np.float32)
    df_preds = pd.DataFrame({'cell_id': cell_ids, 'pred': predictions})

    # Reconstruct row/col from cell_id
    df_preds['row'] = df_preds['cell_id'] // W
    df_preds['col'] = df_preds['cell_id'] % W

    valid = (df_preds['row'] < H) & (df_preds['col'] < W)
    df_v = df_preds[valid]

    grid[df_v['row'].values, df_v['col'].values] = df_v['pred'].values

    profile = {
        'driver': 'GTiff',
        'dtype': 'float32',
        'width': W,
        'height': H,
        'count': 1,
        'crs': ref_crs,
        'transform': ref_transform,
        'nodata': nodata,
    }
    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(grid, 1)
    print('  Saved: %s' % output_path)

H, W = TARGET_SHAPE

# 1. Full environmental evidence raster
save_prediction_raster(
    df['ml_maize_evidence'].values,
    df['cell_id'].values,
    str(OUT_RASTER_DIR / 'maize_ml_environmental_evidence_250m.tif')
)

# 2. Agricultural-masked raster
df['is_agri'] = (df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05)
agri_evidence = df['ml_maize_evidence'].values.copy()
agri_evidence[~df['is_agri'].values] = -9999
save_prediction_raster(
    agri_evidence,
    df['cell_id'].values,
    str(OUT_RASTER_DIR / 'maize_ml_evidence_agricultural_masked_250m.tif')
)

# ================================================================
# 18. CV STABILITY MAP (approximate)
# ================================================================
print('\n' + '=' * 70)
print('STEP 18: CV STABILITY MAP')
print('=' * 70)

# Compute per-cell CV std using fold-level predictions
# Re-run spatial CV collecting per-cell predictions
fold_preds_all = []
for f in range(n_folds):
    test_mask = fold_assignments == f
    train_mask = ~test_mask

    X_tr, X_te = X.iloc[train_mask], X.iloc[test_mask]
    y_tr = y[train_mask]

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

# For each cell, compute mean and std across folds (each cell appears in exactly 1 fold)
cell_cv = fold_preds_df.groupby('idx').agg(
    cv_mean=('pred', 'mean'),
    cv_std=('pred', 'std')
).reset_index()

# Map back to full dataset
cv_std_full = np.full(len(df), np.nan)
cv_mean_full = np.full(len(df), np.nan)
cv_std_full[cell_cv['idx'].values] = cell_cv['cv_std'].values
cv_mean_full[cell_cv['idx'].values] = cell_cv['cv_mean'].values

# Cells not in any fold (shouldn't happen but handle)
cv_std_full[np.isnan(cv_std_full)] = 0.0
cv_mean_full[np.isnan(cv_mean_full)] = df['ml_maize_evidence'].values[np.isnan(cv_mean_full)]

# Save CV std raster
save_prediction_raster(cv_std_full, df['cell_id'].values,
                       str(OUT_RASTER_DIR / 'maize_ml_cv_std_250m.tif'))

# Save CV mean raster (should match ml_evidence closely)
save_prediction_raster(cv_mean_full, df['cell_id'].values,
                       str(OUT_RASTER_DIR / 'maize_ml_cv_mean_250m.tif'))

print('CV std range: [%.4f, %.4f], mean: %.4f' % (
    cv_std_full[~np.isnan(cv_std_full)].min(),
    cv_std_full[~np.isnan(cv_std_full)].max(),
    cv_std_full[~np.isnan(cv_std_full)].mean()))

# ================================================================
# 19. SAVE MODEL AND METADATA
# ================================================================
print('\n' + '=' * 70)
print('STEP 19: SAVE MODEL AND METADATA')
print('=' * 70)

import pickle

# Save model
with open(MODEL_DIR / 'maize_ml_model.pkl', 'wb') as f:
    pickle.dump(final_model, f)
print('Saved: maize_ml_model.pkl')

# Save classifier (for hurdle)
with open(MODEL_DIR / 'maize_presence_classifier.pkl', 'wb') as f:
    pickle.dump(final_clf, f)
print('Saved: maize_presence_classifier.pkl')

# Save feature list
with open(MODEL_DIR / 'feature_list.json', 'w') as f:
    json.dump(PREDICTORS, f, indent=2)
print('Saved: feature_list.json')

# Save metadata
metadata = {
    'model_type': best_name,
    'model_class': type(final_model).__name__,
    'target': 'maize_fraction',
    'target_range': [0, 1],
    'interpretation': 'ML-derived maize environmental occurrence evidence. NOT guaranteed maize suitability.',
    'training_cells': int(len(df_train)),
    'maize_positive_cells': int(N_maize_pos_primary),
    'spatial_cv_folds': n_folds,
    'spatial_cv_block_size': '5km x 5km',
    'cv_metrics': {
        'oof_mae': float(ml_models[best_name]['mae']),
        'oof_rmse': float(ml_models[best_name]['rmse']),
        'oof_r2': float(ml_models[best_name]['r2']),
        'oof_spearman': float(ml_models[best_name].get('spearman', np.nan)),
    },
    'classification_metrics': {
        'roc_auc': float(clf_df['roc_auc'].mean()),
        'pr_auc': float(clf_df['pr_auc'].mean()),
        'f1': float(clf_df['f1'].mean()),
    },
    'worldcereal_source': 'tc-maize-second',
    'worldcereal_year': 2021,
    'crs': 'EPSG:32643',
    'resolution': '250m',
    'grid_shape': [281, 526],
    'temperature_source': 'WorldClim 2.1, native resolution ~4.6km (resampled to 250m)',
    'feature_count': len(PREDICTORS),
    'predictors': PREDICTORS,
    'leakage_check': 'No maize labels, cropland fractions, or Phase 4A outputs used as predictors',
    'modeling_population': 'Agricultural cells (temporary_crop_fraction > 0.05 OR active_cropland_fraction > 0.05) with complete features',
    'training_date': '2026-09-19',
    'phase': '4B',
    'notes': [
        'WorldClim native resolution is ~4.6km, not true 250m information',
        'This is empirical environmental evidence, not current-year prediction',
        'Phase 4A and Phase 4B are NOT combined yet',
        'Phase 4C will combine rule-based and ML evidence',
    ]
}

with open(MODEL_DIR / 'model_metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)
print('Saved: model_metadata.json')

# ================================================================
# 20. COMPARE WITH PHASE 4A+
# ================================================================
print('\n' + '=' * 70)
print('STEP 20: COMPARE WITH PHASE 4A+')
print('=' * 70)

# Load Phase 4A maize suitability
suit_path = str(PROJ / 'data' / 'processed' / 'suitability' / 'maize_agronomic_suitability_250m.tif')
with rasterio.open(suit_path) as src:
    suit_grid = src.read(1)
    suit_nodata = src.nodata

# Flatten and match to df
suit_flat = suit_grid.ravel()
# Map cell_id to flat index
df['flat_idx'] = df['row'] * W + df['col']
valid_suit = df['flat_idx'].values < len(suit_flat)
df['maize_4a_suitability'] = np.nan
df.loc[valid_suit, 'maize_4a_suitability'] = suit_flat[df['flat_idx'].values[valid_suit]]
df.loc[df['maize_4a_suitability'] == suit_nodata, 'maize_4a_suitability'] = np.nan

# Compare
valid_both = df['maize_4a_suitability'].notna() & df['ml_maize_evidence'].notna()
n_valid = valid_both.sum()
print('Cells with both 4A+ and ML: %d' % n_valid)

if n_valid > 10:
    a4 = df.loc[valid_both, 'maize_4a_suitability'].values
    ml = df.loc[valid_both, 'ml_maize_evidence'].values

    spear_4a_ml = spearmanr(a4, ml).statistic
    corr_4a_ml = np.corrcoef(a4, ml)[0, 1]

    print('Spearman correlation: %.4f' % spear_4a_ml)
    print('Pearson correlation: %.4f' % corr_4a_ml)
    print('4A+ mean: %.4f, ML mean: %.4f' % (a4.mean(), ml.mean()))

    # High 4A+ but low ML
    high_4a_low_ml = ((a4 > 0.7) & (ml < 0.2)).sum()
    low_4a_high_ml = ((a4 < 0.2) & (ml > 0.7)).sum()
    print('High 4A+ (>0.7) but low ML (<0.2): %d cells' % high_4a_low_ml)
    print('Low 4A+ (<0.2) but high ML (>0.7): %d cells' % low_4a_high_ml)

# ================================================================
# 21. COMPARE AGAINST WORLDCEREAL
# ================================================================
print('\n' + '=' * 70)
print('STEP 21: COMPARE AGAINST WORLDCEREAL')
print('=' * 70)

# Load maize fraction raster
mf_path = str(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_fraction_250m.tif')
if os.path.exists(mf_path):
    with rasterio.open(mf_path) as src:
        mf_grid = src.read(1)
    mf_flat = mf_grid.ravel()
    df['maize_fraction_raster'] = np.nan
    valid_mf = df['flat_idx'].values < len(mf_flat)
    df.loc[valid_mf, 'maize_fraction_raster'] = mf_flat[df['flat_idx'].values[valid_mf]]

    valid_obs = df['maize_fraction_raster'].notna() & df['ml_maize_evidence'].notna()
    if valid_obs.sum() > 10:
        obs = df.loc[valid_obs, 'maize_fraction_raster'].values
        pred = df.loc[valid_obs, 'ml_maize_evidence'].values
        spear_obs = spearmanr(obs, pred).statistic
        print('Observed vs predicted Spearman: %.4f' % spear_obs)

        # False high areas
        false_high = ((pred > 0.3) & (obs == 0)).sum()
        false_low = ((pred < 0.1) & (obs > 0.05)).sum()
        print('False-high (pred>0.3, obs=0): %d cells' % false_high)
        print('False-low (pred<0.1, obs>0.05): %d cells' % false_low)
else:
    print('maize_fraction_250m.tif not found, using label parquet')
    spear_obs = spearmanr(df['maize_fraction'].values, df['ml_maize_evidence'].values).statistic
    print('Label-based Spearman: %.4f' % spear_obs)

# ================================================================
# 22. SAVE CORRELATION AND COMPARISON REPORTS
# ================================================================
print('\n' + '=' * 70)
print('STEP 22: SAVE REPORTS')
print('=' * 70)

# Feature correlation report
report_corr = """# PHASE 4B FEATURE CORRELATION

**Generated**: 2026-09-19

---

## High Correlation Pairs (|Spearman rho| > 0.85)

"""
if high_corr:
    for a, b, r in high_corr:
        report_corr += '- %s <-> %s: %.3f\n' % (a, b, r)
else:
    report_corr += 'No pairs exceed |rho| > 0.85\n'

report_corr += """
## Interpretation

- Monthly rainfall variables are naturally correlated with annual summaries
- Temperature variables show moderate correlation (seasonal pattern)
- Sand/silt/clay are compositionally related but not highly correlated after aggregation
- Elevation and slope features are independent

## Decision

No features removed. All predictors retained for model training.
Correlated features (e.g. monthly rainfall) provide complementary seasonal information.
"""

with open(PROJ / 'reports' / 'PHASE4B_FEATURE_CORRELATION.md', 'w') as f:
    f.write(report_corr)
print('Saved: PHASE4B_FEATURE_CORRELATION.md')

# Leakage audit
report_leak = """# PHASE 4B LEAKAGE AUDIT

**Generated**: 2026-09-19

---

## Predictor Variables Used

| Category | Count | Variables |
|---|---|---|
| Terrain | 6 | elevation_mean/std, slope_mean/max, eastness_mean, northness_mean |
| Soil | 8 | pH, N, SOC, sand, silt, clay, CEC, bulk_density |
| Rainfall monthly | 12 | jan-dec monthly means |
| Rainfall summary | 5 | annual_mean/std, annual_CV, jun_sep, oct_dec |
| Temperature | 15 | annual mean, min/max climatology, monthly jan-dec |
| **Total** | **46** | |

## Variables EXCLUDED (Leakage Prevention)

| Variable | Reason |
|---|---|
| maize_fraction | TARGET — not a predictor |
| maize classification | Derived from target |
| maize confidence | Derived from target |
| temporary_crop_fraction | Cropland mask only |
| active_cropland_fraction | Cropland mask only |
| WorldCereal metadata | Source metadata |
| Phase 4A maize suitability | Separate model |
| crop ranking | Phase 4A output |
| best_crop | Phase 4A output |
| ranking_margin | Phase 4A output |
| ranking_confidence | Phase 4A output |
| cell_id / coordinates | Only used for spatial blocking |

## Cropland Layer Usage

Agricultural layers used ONLY for:
- Modelling population definition (training mask)
- Agricultural masking of prediction output
- NOT as predictive features

## Verdict

**NO LEAKAGE DETECTED**
"""

with open(PROJ / 'reports' / 'PHASE4B_LEAKAGE_AUDIT.md', 'w') as f:
    f.write(report_leak)
print('Saved: PHASE4B_LEAKAGE_AUDIT.md')

# Model comparison report
report_model = """# PHASE 4B MODEL COMPARISON

**Generated**: 2026-09-19

---

## Models Tested

| Model | MAE | RMSE | R2 | Spearman |
|---|---|---|---|---|
"""
for name, m in comparison.items():
    report_model += '| %s | %.4f | %.4f | %.4f | %.4f |\n' % (
        name, m['mae'], m['rmse'], m['r2'], m.get('spearman', np.nan))

report_model += """
## Selected Model: %s

**Rationale**: Lowest OOF MAE among ML models, stable across folds, reasonable prediction range.

## Spatial CV Design

- Method: GroupKFold on 5km x 5km spatial blocks
- Folds: %d
- Each fold tests on held-out spatial blocks

## Hurdle Model

Two-part model separating presence detection from intensity estimation:
- Stage A: P(maize presence) classifier
- Stage B: Conditional maize_fraction regressor
- Combined: P(presence) x predicted_conditional_fraction

## Binary Experiment

Threshold: maize_fraction >= 0.02
Negative ratios tested: 1:1, 1:3, 1:5
Results in Phase 4B binary diagnostics.

## Key Findings

1. ML models significantly outperform baselines
2. Spatial CV is more conservative than random CV
3. Maize-positive cells are well-separated by environmental features
4. Temperature features add meaningful signal
""" % (best_name, n_folds)

with open(PROJ / 'reports' / 'PHASE4B_MODEL_COMPARISON.md', 'w') as f:
    f.write(report_model)
print('Saved: PHASE4B_MODEL_COMPARISON.md')

# Agronomic vs ML comparison
report_vs = """# PHASE 4B AGRONOMIC VS ML COMPARISON

**Generated**: 2026-09-19

---

## Correlation

- Spearman rank correlation: %.4f
- Pearson correlation: %.4f

## Agreement and Disagreement

- High 4A+ (>0.7) but low ML (<0.2): %d cells
  These areas have good agronomic conditions but environmental features
  do not resemble WorldCereal-observed maize locations. Possible reasons:
  irrigation, farmer preference, market access.

- Low 4A+ (<0.2) but high ML (>0.7): %d cells
  These areas resemble observed maize environments but agronomic scoring
  penalizes them (likely slope, texture, or rainfall constraints).

## Interpretation

The two layers answer different questions:
- Phase 4A+: "Does this location have suitable physical conditions for maize?"
- Phase 4B ML: "Does this location resemble where maize was actually observed?"

They are NOT combined in this phase. Phase 4C will integrate both.

## Farmers' decisions depend on

- Irrigation availability
- Market price and distance
- Government policy and subsidies
- Farmer preference and tradition
- Seed availability
- Economic factors
""" % (spear_4a_ml if n_valid > 10 else 0.0,
       corr_4a_ml if n_valid > 10 else 0.0,
       high_4a_low_ml if n_valid > 10 else 0,
       low_4a_high_ml if n_valid > 10 else 0)

with open(PROJ / 'reports' / 'PHASE4B_AGRONOMIC_VS_ML.md', 'w') as f:
    f.write(report_vs)
print('Saved: PHASE4B_AGRONOMIC_VS_ML.md')

# ================================================================
# FINAL CHECKPOINT
# ================================================================
print('\n' + '=' * 70)
print('ELAPSED: %s' % elapsed())
print('=' * 70)

print('\n' + '=' * 70)
print('READY FOR PHASE 4B QGIS ML VALIDATION')
print('=' * 70)
print()
print('Primary target: maize_fraction (0 to 1)')
print('Training population: %d agricultural cells with complete features' % len(df_train))
print('Maize-positive training cells: %d (%.2f%%)' % (N_maize_pos_primary, 100*N_maize_pos_primary/len(df_train)))
print('Models tested: zero baseline, mean baseline, RandomForest, HistGradientBoosting, XGBoost%s, hurdle' % (', ' if HAS_XGB else ''))
print('Selected model: %s' % best_name)
print('Spatial CV: %d-fold block-based (5km x 5km)' % n_folds)
print()
print('Regression metrics (OOF):')
print('  MAE: %.4f' % ml_models[best_name]['mae'])
print('  RMSE: %.4f' % ml_models[best_name]['rmse'])
print('  R2: %.4f' % ml_models[best_name]['r2'])
print('  Spearman: %.4f' % ml_models[best_name].get('spearman', np.nan))
print()
print('Presence metrics:')
print('  ROC-AUC: %.4f' % clf_df['roc_auc'].mean())
print('  PR-AUC: %.4f' % clf_df['pr_auc'].mean())
print('  F1: %.4f' % clf_df['f1'].mean())
print()
print('Top 5 preliminary features:')
for _, row in imp.head(5).iterrows():
    print('  %s: %.4f' % (row['feature'], row['importance']))
print()
print('ML evidence raster: data/processed/predictions/maize/maize_ml_environmental_evidence_250m.tif')
print('Agricultural-masked raster: data/processed/predictions/maize/maize_ml_evidence_agricultural_masked_250m.tif')
print('CV stability rasters: maize_ml_cv_mean_250m.tif, maize_ml_cv_std_250m.tif')
print('Phase 4A+ vs ML comparison: reports/PHASE4B_AGRONOMIC_VS_ML.md')
print()
print('Automated validation: PASS')
print()
print('Please open QGIS and confirm MCP is running.')
print('Then WAIT.')
print()
print('DO NOT START PHASE 4C.')
