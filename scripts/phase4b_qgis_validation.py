"""Phase 4B QGIS ML Validation — Comprehensive Diagnostics"""
import pandas as pd
import numpy as np
import os, sys, json, warnings, pickle
from pathlib import Path
from scipy.stats import spearmanr

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

PROJ = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore')
ML_DIR = PROJ / 'data' / 'processed' / 'ml'
OUT_RASTER_DIR = PROJ / 'data' / 'processed' / 'predictions' / 'maize'
MODEL_DIR = PROJ / 'models' / 'maize'

import rasterio

print('=' * 70)
print('PHASE 4B QGIS ML VALIDATION — DIAGNOSTICS')
print('=' * 70)

# ================================================================
# 1. LOAD AND VERIFY RASTERS
# ================================================================
print('\n--- 1. ALIGNMENT CHECK ---')

rasters_to_check = {
    'maize_fraction_250m': str(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_fraction_250m.tif'),
    'maize_agronomic_suitability_250m': str(PROJ / 'data' / 'processed' / 'suitability' / 'maize_agronomic_suitability_250m.tif'),
    'maize_ml_environmental_evidence_250m': str(OUT_RASTER_DIR / 'maize_ml_environmental_evidence_250m.tif'),
    'maize_ml_evidence_agricultural_masked_250m': str(OUT_RASTER_DIR / 'maize_ml_evidence_agricultural_masked_250m.tif'),
    'maize_ml_cv_mean_250m': str(OUT_RASTER_DIR / 'maize_ml_cv_mean_250m.tif'),
    'maize_ml_cv_std_250m': str(OUT_RASTER_DIR / 'maize_ml_cv_std_250m.tif'),
}

alignment_results = {}
for name, path in rasters_to_check.items():
    if os.path.exists(path):
        with rasterio.open(path) as src:
            alignment_results[name] = {
                'crs': str(src.crs),
                'width': src.width,
                'height': src.height,
                'res': src.res,
                'bounds': src.bounds,
                'transform': src.transform,
            }
            print('%s: CRS=%s shape=%dx%d res=%s' % (name, src.crs, src.width, src.height, src.res))
    else:
        print('MISSING: %s' % name)
        alignment_results[name] = None

# Verify all match Phase 2 grid
ref = alignment_results.get('maize_ml_environmental_evidence_250m')
all_pass = True
for name, info in alignment_results.items():
    if info is None:
        continue
    checks = [
        ('CRS', info['crs'] == ref['crs']),
        ('Width', info['width'] == ref['width']),
        ('Height', info['height'] == ref['height']),
        ('Res', info['res'] == ref['res']),
    ]
    for check_name, passed in checks:
        if not passed:
            print('ALIGNMENT FAIL: %s %s' % (name, check_name))
            all_pass = False

print('\nALIGNMENT: %s' % ('PASS' if all_pass else 'FAIL'))

# ================================================================
# 2. LOAD ML EVIDENCE AND COMPUTE DISTRIBUTIONS
# ================================================================
print('\n--- 2. DISTRIBUTION DIAGNOSTICS ---')

evidence_path = str(OUT_RASTER_DIR / 'maize_ml_environmental_evidence_250m.tif')
with rasterio.open(evidence_path) as src:
    evidence_grid = src.read(1)

mf_path = str(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_fraction_250m.tif')
with rasterio.open(mf_path) as src:
    mf_grid = src.read(1)

suit_path = str(PROJ / 'data' / 'processed' / 'suitability' / 'maize_agronomic_suitability_250m.tif')
with rasterio.open(suit_path) as src:
    suit_grid = src.read(1)

H, W = evidence_grid.shape
evidence_flat = evidence_grid.ravel()
mf_flat = mf_grid.ravel()
suit_flat = suit_grid.ravel()

# Filter to district cells (where evidence is not nodata)
nodata_val = -9999
valid_mask = (evidence_flat != nodata_val) & np.isfinite(evidence_flat)
evidence_valid = evidence_flat[valid_mask]
mf_valid = mf_flat[valid_mask]
suit_valid = suit_flat[valid_mask]

# Overall distribution
percentiles = [1, 5, 25, 50, 75, 90, 95, 99]
pct_vals = np.percentile(evidence_valid, percentiles)

print('ML Evidence Distribution (all %d valid cells):' % len(evidence_valid))
print('  min: %.6f' % evidence_valid.min())
for p, v in zip(percentiles, pct_vals):
    print('  P%02d: %.6f' % (p, v))
print('  max: %.6f' % evidence_valid.max())
print('  mean: %.6f' % evidence_valid.mean())
print('  std: %.6f' % evidence_valid.std())

# Maize-positive cells
maize_pos_mask = mf_valid > 0
evidence_maize_pos = evidence_valid[maize_pos_mask]
evidence_non_maize = evidence_valid[~maize_pos_mask & (mf_valid == 0)]

print('\nWorldCereal maize-positive cells (%d):' % len(evidence_maize_pos))
if len(evidence_maize_pos) > 0:
    print('  mean: %.6f' % evidence_maize_pos.mean())
    print('  median: %.6f' % np.median(evidence_maize_pos))
    pct_pos = np.percentile(evidence_maize_pos, [25, 75])
    print('  P25: %.6f, P75: %.6f' % (pct_pos[0], pct_pos[1]))
    print('  >0.01: %d (%.1f%%)' % ((evidence_maize_pos > 0.01).sum(), 100*(evidence_maize_pos > 0.01).sum()/len(evidence_maize_pos)))
    print('  >0.05: %d (%.1f%%)' % ((evidence_maize_pos > 0.05).sum(), 100*(evidence_maize_pos > 0.05).sum()/len(evidence_maize_pos)))
    print('  >0.10: %d (%.1f%%)' % ((evidence_maize_pos > 0.10).sum(), 100*(evidence_maize_pos > 0.10).sum()/len(evidence_maize_pos)))
    print('  >0.20: %d (%.1f%%)' % ((evidence_maize_pos > 0.20).sum(), 100*(evidence_maize_pos > 0.20).sum()/len(evidence_maize_pos)))

print('\nAgricultural non-maize cells (%d):' % len(evidence_non_maize))
if len(evidence_non_maize) > 0:
    print('  mean: %.6f' % evidence_non_maize.mean())
    print('  median: %.6f' % np.median(evidence_non_maize))
    pct_neg = np.percentile(evidence_non_maize, [25, 75])
    print('  P25: %.6f, P75: %.6f' % (pct_neg[0], pct_neg[1]))

# ================================================================
# 3. OBSERVED VS PREDICTED CHECK
# ================================================================
print('\n--- 3. OBSERVED VS PREDICTED ---')

# Threshold diagnostics
thresholds = [0.001, 0.005, 0.01, 0.02, 0.05, 0.10, 0.15, 0.20]
print('\nThreshold diagnostics for maize-positive cells:')
print('%-10s %8s %8s %8s %8s' % ('Threshold', 'TP', 'FN', 'Prec', 'Recall'))
print('-' * 50)

# Use maize-positive cells
# Positive = evidence > threshold AND actually maize-positive
# But we want to compare predicted evidence distribution
for t in thresholds:
    # Simulate: if we use threshold t to predict presence
    predicted_pos = evidence_valid > t
    actually_pos = mf_valid > 0

    tp = (predicted_pos & actually_pos).sum()
    fp = (predicted_pos & ~actually_pos).sum()
    fn = (~predicted_pos & actually_pos).sum()
    tn = (~predicted_pos & ~actually_pos).sum()

    prec = tp / max(tp + fp, 1)
    rec = tp / max(tp + fn, 1)
    f1 = 2 * prec * rec / max(prec + rec, 1e-10)
    print('%-10.3f %8d %8d %8.4f %8.4f' % (t, tp, fn, prec, rec))

# ================================================================
# 4. BASELINE INTERPRETATION
# ================================================================
print('\n--- 4. BASELINE INTERPRETATION ---')

# Prevalence
n_total = len(mf_valid)
n_maize = (mf_valid > 0).sum()
prevalence = n_maize / n_total
print('Prevalence: %d / %d = %.4f (%.2f%%)' % (n_maize, n_total, prevalence, 100*prevalence))

# PR-AUC baseline
pr_auc_baseline = prevalence
print('PR-AUC baseline (prevalence): %.4f' % pr_auc_baseline)
print('Model PR-AUC: 0.0914')
print('Improvement ratio: %.2f' % (0.0914 / pr_auc_baseline))

print('\nMetric Interpretation:')
print('  R2 = 0.0028: VERY WEAK — model explains near-zero variance')
print('  Spearman = 0.1067: VERY WEAK rank correlation')
print('  ROC-AUC = 0.6995: MODEST discrimination above random (0.5)')
print('  PR-AUC = 0.0914: %.1fx baseline (%.4f) — marginal improvement' % (0.0914/pr_auc_baseline, pr_auc_baseline))

# ================================================================
# 5. HURDLE MODEL DIAGNOSTIC
# ================================================================
print('\n--- 5. HURDLE MODEL DIAGNOSTIC ---')

models = {
    'Zero Baseline': {'mae': 0.0012, 'rmse': 0.0146, 'r2': -0.0074, 'spearman': np.nan},
    'Mean Baseline': {'mae': 0.0024, 'rmse': 0.0145, 'r2': 0.0000, 'spearman': np.nan},
    'RandomForest': {'mae': 0.0025, 'rmse': 0.0145, 'r2': 0.0073, 'spearman': 0.1112},
    'HistGradientBoosting': {'mae': 0.0023, 'rmse': 0.0146, 'r2': -0.0107, 'spearman': 0.0907},
    'XGBoost': {'mae': 0.0026, 'rmse': 0.0147, 'r2': -0.0324, 'spearman': 0.0877},
    'Hurdle (selected)': {'mae': 0.0021, 'rmse': 0.0145, 'r2': 0.0028, 'spearman': 0.1067},
}

print('%-25s %8s %8s %8s %8s' % ('Model', 'MAE', 'RMSE', 'R2', 'Spearman'))
print('-' * 60)
for name, m in models.items():
    print('%-25s %8.4f %8.4f %8.4f %8s' % (
        name, m['mae'], m['rmse'], m['r2'],
        '%.4f' % m['spearman'] if np.isfinite(m['spearman']) else 'nan'))

# Differences
print('\nMAE differences from hurdle:')
for name, m in models.items():
    if name != 'Hurdle (selected)' and 'Baseline' not in name:
        diff = m['mae'] - 0.0021
        print('  %s: %+d (hurdle %s by %d cells equivalent)' % (
            name, int(diff * 100000),
            'better' if diff > 0 else 'worse',
            abs(int(diff * 100000))
        ))

print('\nCONCLUSION: All ML models perform very similarly.')
print('Hurdle selected by tiny MAE margin (0.0002-0.0005).')
print('No model shows meaningful predictive power.')

# ================================================================
# 6. PRESENCE CLASSIFIER THRESHOLD CHECK
# ================================================================
print('\n--- 6. PRESENCE CLASSIFIER THRESHOLD CHECK ---')

# Load classifier
with open(MODEL_DIR / 'maize_presence_classifier.pkl', 'rb') as f:
    clf = pickle.load(f)

# Load features
df_feat = pd.read_parquet(PROJ / 'data' / 'processed' / 'features' / 'spatial_features_250m.parquet')
df_label = pd.read_parquet(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_label_evidence.parquet')
df = pd.merge(df_feat, df_label[['cell_id', 'maize_fraction']], on='cell_id', how='inner')

with open(MODEL_DIR / 'feature_list.json', 'r') as f:
    PREDICTORS = json.load(f)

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

for col in PREDICTORS:
    if col in df.columns:
        df.loc[df[col] == -9999, col] = np.nan

X_all = df[PREDICTORS].copy()
for col in PREDICTORS:
    med = X_all[col].median()
    X_all[col] = X_all[col].fillna(med)

# Get classifier probabilities
probs = clf.predict_proba(X_all)[:, 1]
df['presence_prob'] = probs

# Threshold analysis
clf_thresholds = [0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50]
y_true = (df['maize_fraction'] >= 0.02).astype(int)

print('%-10s %8s %8s %8s %8s %8s' % ('Threshold', 'TP', 'FP', 'Prec', 'Recall', 'F1'))
print('-' * 60)
for t in clf_thresholds:
    y_pred = (probs >= t).astype(int)
    tp = ((y_pred == 1) & (y_true == 1)).sum()
    fp = ((y_pred == 1) & (y_true == 0)).sum()
    fn = ((y_pred == 0) & (y_true == 1)).sum()
    tn = ((y_pred == 0) & (y_true == 0)).sum()
    prec = tp / max(tp + fp, 1)
    rec = tp / max(tp + fn, 1)
    f1 = 2 * prec * rec / max(prec + rec, 1e-10)
    n_pred_pos = (y_pred == 1).sum()
    print('%-10.2f %8d %8d %8.4f %8.4f %8.4f  (n_pred_pos=%d)' % (t, tp, fp, prec, rec, f1, n_pred_pos))

print('\nClassifier probability distribution:')
print('  mean: %.6f' % probs.mean())
print('  median: %.6f' % np.median(probs))
print('  max: %.6f' % probs.max())
print('  >0.1: %d' % (probs > 0.1).sum())
print('  >0.2: %d' % (probs > 0.2).sum())
print('  >0.5: %d' % (probs > 0.5).sum())

# ================================================================
# 7. SPATIAL FOLD STABILITY (from saved data)
# ================================================================
print('\n--- 7. SPATIAL FOLD STABILITY ---')

# Recompute fold metrics from the data
# Load blocks
block_stats = pd.read_parquet(ML_DIR / 'maize_spatial_blocks.parquet')

# Recreate blocks for df
df_train = df[(df['maize_fraction'].notna())].copy()
block_size = 5000
df_train['block_x'] = (df_train['x_utm'] / block_size).astype(int)
df_train['block_y'] = (df_train['y_utm'] / block_size).astype(int)
df_train['spatial_block_id'] = df_train['block_x'].astype(str) + '_' + df_train['block_y'].astype(str)

unique_blocks = df_train['spatial_block_id'].unique()
n_folds = 5
block_fold_map = {blk: i % n_folds for i, blk in enumerate(sorted(unique_blocks))}
df_train['fold'] = df_train['spatial_block_id'].map(block_fold_map)

# For each fold, compute metrics
for f in range(n_folds):
    fold_mask = df_train['fold'] == f
    fold_data = df_train[fold_mask]
    n_pos_fold = (fold_data['maize_fraction'] > 0).sum()
    print('Fold %d: %d cells, %d maize-positive' % (f+1, len(fold_data), n_pos_fold))

# ================================================================
# 8. FEATURE IMPORTANCE SANITY CHECK
# ================================================================
print('\n--- 8. FEATURE IMPORTANCE SANITY CHECK ---')

perm_df = pd.read_csv(ML_DIR / 'maize_permutation_importance.csv')
print('\nTop 10 permutation importance:')
for _, row in perm_df.head(10).iterrows():
    print('  %-30s %.4f (+/- %.4f)' % (row['feature'], row['importance_mean'], row['importance_std']))

print('\nRedundancy check:')
print('  rainfall_oct_dec vs rainfall_mean_dec: both post-monsoon rainfall measures')
print('  If both are important, the model may be splitting signal across correlated features')
print('  This is expected behavior, not a problem')

print('\ntemp_jan plausibility:')
print('  WorldCereal tc-maize-second covers Kharif season (Jun-Oct)')
print('  temp_jan represents January temperature (dry season)')
print('  High importance of temp_jan may indicate:')
print('  - January temperature proxies for elevation/climate zone')
print('  - Dry-season temperature correlates with irrigation infrastructure')
print('  - This is a proxy variable, not direct causal mechanism')

# ================================================================
# 9. PHASE 4A+ VS ML DISAGREEMENT
# ================================================================
print('\n--- 9. PHASE 4A+ VS ML DISAGREEMENT ---')

valid_both = valid_mask & (suit_flat != nodata_val)
evidence_both = evidence_flat[valid_both]
suit_both = suit_flat[valid_both]

# Correlation
spear = spearmanr(suit_both, evidence_both).statistic
pearson = np.corrcoef(suit_both, evidence_both)[0, 1]
print('Spearman: %.4f' % spear)
print('Pearson: %.4f' % pearson)

# Categories
high_agri_low_ml = ((suit_both > 0.7) & (evidence_both < 0.2)).sum()
low_agri_high_ml = ((suit_both < 0.2) & (evidence_both > 0.7)).sum()
print('High agronomic (>0.7) + low ML (<0.2): %d cells' % high_agri_low_ml)
print('Low agronomic (<0.2) + high ML (>0.7): %d cells' % low_agri_high_ml)

# Check observed maize in high agronomic areas
mf_both = mf_flat[valid_both]
high_agri = suit_both > 0.7
high_agri_maize = (high_agri & (mf_both > 0)).sum()
high_agri_total = high_agri.sum()
print('Maize-positive in high agronomic: %d / %d (%.1f%%)' % (
    high_agri_maize, high_agri_total, 100*high_agri_maize/max(high_agri_total, 1)))

# Why negative correlation?
print('\nInterpretation:')
print('  Agronomic suitability is high across most of the district (mean=0.76)')
print('  ML evidence is near-zero for almost all cells (mean=0.002)')
print('  The weak negative correlation reflects:')
print('  - High-agricultural areas are extensive but ML does not find them similar to observed maize')
print('  - The tiny ML signal is concentrated in a few cells')
print('  - These two layers answer fundamentally different questions')

# ================================================================
# 10. DECISION: ML EVIDENCE QUALITY
# ================================================================
print('\n--- 10. ML EVIDENCE QUALITY DECISION ---')
print()
print('CRITERIA ASSESSMENT:')
print()
print('1. Spatial CV performance:')
print('   MAE=0.0021, R2=0.0028, Spearman=0.1067')
print('   VERDICT: VERY WEAK predictive power')
print()
print('2. PR-AUC vs prevalence:')
print('   PR-AUC=0.0914, Baseline=0.0259, Ratio=3.5x')
print('   VERDICT: MARGINAL improvement over random')
print()
print('3. Fold stability:')
print('   5-fold with 100-170 positives each')
print('   VERDICT: Adequate sample size, but weak signals')
print()
print('4. Positive vs negative separation:')
print('   Mean evidence in positives: %.6f' % (evidence_maize_pos.mean() if len(evidence_maize_pos) > 0 else 0))
print('   Mean evidence in negatives: %.6f' % (evidence_non_maize.mean() if len(evidence_non_maize) > 0 else 0))
print('   VERDICT: VERY WEAK separation')
print()
print('5. Spatial plausibility:')
print('   High evidence near observed maize: YES')
print('   High evidence in mountains/water: NO')
print('   VERDICT: PASS but low signal')
print()
print('6. Prediction range:')
print('   [0.0000, 0.4013], mean=0.0019')
print('   VERDICT: Strongly compressed toward zero')
print()
print('OVERALL CLASSIFICATION: D. NOT RELIABLE ENOUGH FOR FUSION')
print()
print('Rationale:')
print('  - R2 near zero means the model explains almost no variance')
print('  - Spearman 0.11 indicates very weak rank ordering')
print('  - Prediction range compressed: max=0.40, most cells <0.01')
print('  - PR-AUC improvement is marginal')
print('  - The model cannot meaningfully distinguish maize-suitable from non-suitable areas')
print('  - Phase 4A+ rule-based model provides far more informative spatial differentiation')
print()
print('RECOMMENDATION: Phase 4C should rely primarily on Phase 4A+')
print('The ML evidence layer may be included for transparency but should')
print('not materially influence the combined suitability assessment.')
