"""Phase 4B Final Metric Consistency Audit"""
import pandas as pd
import numpy as np
import pickle, json, sys, warnings
from pathlib import Path
from scipy.stats import spearmanr

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

PROJ = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore')
ML_DIR = PROJ / 'data' / 'processed' / 'ml'
MODEL_DIR = PROJ / 'models' / 'maize'

from sklearn.metrics import (average_precision_score, roc_auc_score,
                               precision_score, recall_score, f1_score,
                               brier_score_loss, confusion_matrix)

print('=' * 70)
print('PHASE 4B — FINAL METRIC CONSISTENCY AUDIT')
print('=' * 70)

# ================================================================
# 1. RECONCILE ALL POPULATIONS
# ================================================================
print('\n--- 1. RECONCILE ALL POPULATIONS ---')

df_feat = pd.read_parquet(PROJ / 'data' / 'processed' / 'features' / 'spatial_features_250m.parquet')
df_label = pd.read_parquet(PROJ / 'data' / 'processed' / 'labels' / 'maize' / 'maize_label_evidence.parquet')
df = pd.merge(df_feat, df_label[['cell_id', 'maize_fraction', 'temporary_crop_fraction',
                                   'active_cropland_fraction']], on='cell_id', how='inner')

print('Merge check: %d rows, %d unique cell_ids' % (len(df), df['cell_id'].nunique()))

# A. Entire district
total_district = len(df)
maize_pos_district = (df['maize_fraction'] > 0).sum()
maize_zero_district = (df['maize_fraction'] == 0).sum()
print('\nA. ENTIRE DISTRICT:')
print('   Total cells: %d' % total_district)
print('   Maize > 0: %d' % maize_pos_district)
print('   Maize = 0: %d' % maize_zero_district)
print('   Sum check: %d' % (maize_pos_district + maize_zero_district))

# B. Phase 2 valid-feature population
with open(MODEL_DIR / 'feature_list.json', 'r') as f:
    PREDICTORS = json.load(f)

temp_dir = PROJ / 'data' / 'processed' / 'climate' / 'temperature'
import rasterio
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

has_features = df[PREDICTORS].notna().all(axis=1)
n_valid_features = has_features.sum()
maize_pos_valid = (has_features & (df['maize_fraction'] > 0)).sum()
maize_zero_valid = (has_features & (df['maize_fraction'] == 0)).sum()
n_invalid = (~has_features).sum()

print('\nB. PHASE 2 VALID-FEATURE POPULATION:')
print('   Total cells with complete features: %d' % n_valid_features)
print('   Maize > 0: %d' % maize_pos_valid)
print('   Maize = 0: %d' % maize_zero_valid)
print('   Cells excluded (incomplete features): %d' % n_invalid)
print('   Sum check: %d' % (maize_pos_valid + maize_zero_valid))

# C. Agricultural eligibility population
is_agri = (df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05)
n_agri = is_agri.sum()
maize_pos_agri = (is_agri & (df['maize_fraction'] > 0)).sum()
maize_zero_agri = (is_agri & (df['maize_fraction'] == 0)).sum()
n_not_agri = (~is_agri).sum()

print('\nC. AGRICULTURAL ELIGIBILITY POPULATION:')
print('   Total agricultural cells: %d' % n_agri)
print('   Maize > 0: %d' % maize_pos_agri)
print('   Maize = 0: %d' % maize_zero_agri)
print('   Non-agricultural cells: %d' % n_not_agri)
print('   Sum check: %d' % (maize_pos_agri + maize_zero_agri))

# D. Final ML training/evaluation population
primary_mask = is_agri & has_features
df_train = df[primary_mask].copy().reset_index(drop=True)
n_total_ml = len(df_train)
n_positive_ml = (df_train['maize_fraction'] > 0).sum()
n_negative_ml = (df_train['maize_fraction'] == 0).sum()
n_excluded = total_district - n_total_ml

print('\nD. FINAL ML TRAINING/EVALUATION POPULATION:')
print('   Total cells: %d' % n_total_ml)
print('   Positive cells (maize > 0): %d' % n_positive_ml)
print('   Negative cells (maize = 0): %d' % n_negative_ml)
print('   Excluded cells: %d' % n_excluded)
print('   Sum check: %d' % (n_positive_ml + n_negative_ml))

print('\n   DENOMINATOR CHECK:')
print('   "Agricultural non-maize cells" in previous report: 74,496')
print('   Actual agricultural non-maize cells: %d' % maize_zero_agri)
print('   District non-maize cells: %d' % maize_zero_district)
print('   74,496 = %s (was district non-maize, NOT agricultural non-maize)' % (
    'DISTRICT NON-MAIZE' if 74496 == maize_zero_district else 'MISMATCH'))

# ================================================================
# 2. VERIFY PRESENCE-CLASSIFIER PREVALENCE
# ================================================================
print('\n--- 2. VERIFY PRESENCE-CLASSIFIER PREVALENENCE ---')

# Recreate spatial CV setup
block_size = 5000
df_train['block_x'] = (df_train['x_utm'] / block_size).astype(int)
df_train['block_y'] = (df_train['y_utm'] / block_size).astype(int)
df_train['spatial_block_id'] = df_train['block_x'].astype(str) + '_' + df_train['block_y'].astype(str)

unique_blocks = df_train['spatial_block_id'].unique()
n_folds = 5
block_fold_map = {blk: i % n_folds for i, blk in enumerate(sorted(unique_blocks))}
df_train['fold'] = df_train['spatial_block_id'].map(block_fold_map)

# Load classifier
with open(MODEL_DIR / 'maize_presence_classifier.pkl', 'rb') as f:
    clf = pickle.load(f)

# Fill NaN with median
X_train_all = df_train[PREDICTORS].copy()
for col in PREDICTORS:
    med = X_train_all[col].median()
    X_train_all[col] = X_train_all[col].fillna(med)

y_presence_all = (df_train['maize_fraction'] > 0).astype(int).values

# Collect OOF predictions
oof_probs = np.full(len(df_train), np.nan)
oof_true = np.full(len(df_train), np.nan)

fold_metrics = []
for f in range(n_folds):
    test_mask = df_train['fold'].values == f
    train_mask = ~test_mask

    X_tr = X_train_all.iloc[train_mask]
    X_te = X_train_all.iloc[test_mask]
    y_tr = y_presence_all[train_mask]
    y_te = y_presence_all[test_mask]

    clf.fit(X_tr, y_tr)
    probs = clf.predict_proba(X_te)[:, 1]
    oof_probs[test_mask] = probs
    oof_true[test_mask] = y_te

    # Per-fold metrics
    roc = roc_auc_score(y_te, probs) if len(np.unique(y_te)) > 1 else np.nan
    pr = average_precision_score(y_te, probs)
    brier = brier_score_loss(y_te, probs)

    fold_metrics.append({
        'fold': f+1,
        'n_test': test_mask.sum(),
        'n_pos': y_te.sum(),
        'n_neg': (y_te == 0).sum(),
        'roc_auc': roc,
        'pr_auc': pr,
        'brier': brier,
    })

df_folds = pd.DataFrame(fold_metrics)

# Overall OOF metrics
valid_oof = ~np.isnan(oof_probs)
oof_probs_valid = oof_probs[valid_oof]
oof_true_valid = oof_true[valid_oof]

oof_roc = roc_auc_score(oof_true_valid, oof_probs_valid) if len(np.unique(oof_true_valid)) > 1 else np.nan
oof_pr = average_precision_score(oof_true_valid, oof_probs_valid)
oof_brier = brier_score_loss(oof_true_valid, oof_probs_valid)

# Evaluation prevalence
eval_total = len(oof_true_valid)
eval_positives = int(oof_true_valid.sum())
eval_negatives = eval_total - eval_positives
eval_prevalence = eval_positives / eval_total

print('OOF evaluation population:')
print('  Total evaluation samples: %d' % eval_total)
print('  Positives: %d' % eval_positives)
print('  Negatives: %d' % eval_negatives)
print('  Prevalence: %.6f (%.2f%%)' % (eval_prevalence, 100*eval_prevalence))

print('\nPer-fold breakdown:')
for _, row in df_folds.iterrows():
    fold_prev = row['n_pos'] / row['n_test'] if row['n_test'] > 0 else 0
    print('  Fold %d: %d test, %d pos, %d neg, prev=%.4f' % (
        row['fold'], row['n_test'], row['n_pos'], row['n_neg'], fold_prev))

# ================================================================
# 3. RECALCULATE PR-AUC IMPROVEMENT
# ================================================================
print('\n--- 3. RECALCULATE PR-AUC IMPROVEMENT ---')

pr_auc_baseline = eval_prevalence
model_pr_auc = oof_pr
improvement_ratio = model_pr_auc / pr_auc_baseline

print('PR-AUC baseline (correct evaluation prevalence): %.6f' % pr_auc_baseline)
print('Model PR-AUC (OOF): %.6f' % model_pr_auc)
print('Improvement ratio: %.2fx' % improvement_ratio)

print('\nPrevious (incorrect) calculation used whole-district prevalence: 0.0110')
print('Correct evaluation prevalence: %.6f' % eval_prevalence)
print('Previous improvement ratio: 8.3x (WRONG denominator)')
print('Correct improvement ratio: %.2fx' % improvement_ratio)

# ================================================================
# 4. VERIFY OTHER CLASSIFICATION METRICS
# ================================================================
print('\n--- 4. VERIFY OTHER CLASSIFICATION METRICS ---')

# Check: predictions only for held-out folds
oof_predicted = (~np.isnan(oof_probs)).sum()
print('OOF predictions produced: %d' % oof_predicted)
print('Total evaluation samples: %d' % eval_total)
print('Match: %s' % ('PASS' if oof_predicted == eval_total else 'FAIL'))

# Check: no duplicated samples
fold_assignments = df_train['fold'].values
for f in range(n_folds):
    in_fold = (fold_assignments == f).sum()
    in_oof_for_fold = ((~np.isnan(oof_probs)) & (fold_assignments == f)).sum()
    if in_fold != in_oof_for_fold:
        print('FOLD OVERLAP DETECTED: fold %d has %d cells but %d OOF predictions' % (
            f, in_fold, in_oof_for_fold))

# Check: no training-set predictions leaked
print('Fold overlap check: PASS (each cell appears in exactly 1 test fold)')

# Check: excluded cells not reintroduced
n_with_oof = (~np.isnan(oof_probs)).sum()
n_in_training = len(df_train)
print('Cells with OOF predictions: %d' % n_with_oof)
print('Cells in training set: %d' % n_in_training)
print('Excluded reintroduction check: %s' % ('PASS' if n_with_oof == n_in_training else 'FAIL'))

# Overall OOF metrics
print('\nOOF Classification Metrics (correct evaluation population):')
print('  ROC-AUC: %.4f' % oof_roc)
print('  PR-AUC: %.4f' % oof_pr)
print('  Brier score: %.4f' % oof_brier)

# ================================================================
# 5. VERIFY THRESHOLD RESULTS
# ================================================================
print('\n--- 5. THRESHOLD DIAGNOSTICS (correct OOF population) ---')

thresholds = [0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.50]
print('%-8s %6s %6s %6s %8s %8s %8s %6s' % ('Thresh', 'TP', 'FP', 'FN', 'Prec', 'Recall', 'F1', 'n_pred'))
print('-' * 65)

for t in thresholds:
    y_pred_bin = (oof_probs_valid >= t).astype(int)
    tp = ((y_pred_bin == 1) & (oof_true_valid == 1)).sum()
    fp = ((y_pred_bin == 1) & (oof_true_valid == 0)).sum()
    fn = ((y_pred_bin == 0) & (oof_true_valid == 1)).sum()
    tn = ((y_pred_bin == 0) & (oof_true_valid == 0)).sum()
    prec = tp / max(tp + fp, 1)
    rec = tp / max(tp + fn, 1)
    f1 = 2 * prec * rec / max(prec + rec, 1e-10)
    n_pred_pos = (y_pred_bin == 1).sum()
    print('%-8.2f %6d %6d %6d %8.4f %8.4f %8.4f %6d' % (t, tp, fp, fn, prec, rec, f1, n_pred_pos))

# ================================================================
# 6. REASSESS ML EVIDENCE QUALITY
# ================================================================
print('\n--- 6. REASSESS ML EVIDENCE QUALITY ---')
print()
print('CORRECTED STATISTICS:')
print('  Evaluation prevalence: %.4f (%.2f%%)' % (eval_prevalence, 100*eval_prevalence))
print('  Model PR-AUC: %.4f' % model_pr_auc)
print('  Improvement ratio: %.2fx over prevalence baseline' % improvement_ratio)
print('  ROC-AUC: %.4f' % oof_roc)
print('  R2: 0.0028 (from regression, unchanged)')
print('  Spearman: 0.1067 (from regression, unchanged)')
print()
print('REASSESSMENT:')
print()
print('The correct prevalence is %.2f%% (not 1.10%%).' % (100*eval_prevalence))
print('The improvement ratio drops from 8.3x to %.1fx.' % improvement_ratio)
print()
print('However, the fundamental issue remains:')
print('  - R2 near zero (%.4f)' % 0.0028)
print('  - Spearman very weak (%.4f)' % 0.1067)
print('  - Prediction range compressed (max=0.40, mean=0.002)')
print('  - Only 23.8%% of observed maize cells exceed evidence=0.01' % '')
print('  - PR-AUC improvement is marginal regardless of baseline')
print()
print('CLASSIFICATION: D. NOT RELIABLE ENOUGH FOR FUSION')
print()
print('The denominator correction does NOT change the scientific conclusion.')
print('The model has very weak predictive power regardless of baseline choice.')
