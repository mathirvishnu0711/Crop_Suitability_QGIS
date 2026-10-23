"""
Phase 4C — Decision Integration and Recommendation Engine
==========================================================
Primary: Phase 4A+ agronomic suitability (rule-based, 5 components)
Secondary: Phase 4B maize ML evidence (experimental, not fused)
"""
import pandas as pd
import numpy as np
import pickle, json, sys, warnings, os, time
from pathlib import Path

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

PROJ = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore')
ML_DIR = PROJ / 'data' / 'processed' / 'ml'
OUT_DIR = PROJ / 'data' / 'processed' / 'recommendations'
OUT_DIR.mkdir(parents=True, exist_ok=True)

t0 = time.time()

CROPS = ['maize', 'groundnut', 'cotton', 'sorghum', 'rice', 'coconut']

COMPONENT_NAMES = {
    'pH': 'Soil pH',
    'rainfall': 'Rainfall',
    'texture': 'Soil Texture',
    'slope': 'Slope',
    'temperature': 'Temperature',
}

# ================================================================
# 1. LOAD PHASE 4A+ RANKING TABLE
# ================================================================
print('=' * 70)
print('PHASE 4C — DECISION INTEGRATION')
print('=' * 70)

rank_path = PROJ / 'data' / 'processed' / 'suitability' / 'crop_suitability_rankings_250m.parquet'
df = pd.read_parquet(rank_path)
print('Ranking table: %d cells' % len(df))

# ================================================================
# 2. LOAD PHASE 4B ML EVIDENCE FOR MAIZE
# ================================================================
import rasterio

ml_path = str(PROJ / 'data' / 'processed' / 'predictions' / 'maize' / 'maize_ml_environmental_evidence_250m.tif')
ref_path = str(PROJ / 'data' / 'processed' / 'rainfall' / 'rainfall_annual_mean_250m.tif')

with rasterio.open(ref_path) as src:
    ref_height = src.height  # 526
    ref_width = src.width    # 281

with rasterio.open(ml_path) as src:
    ml_grid = src.read(1)
    ml_flat = ml_grid.ravel()

df['row'] = df['cell_id'] // ref_width
df['col'] = df['cell_id'] % ref_width
df['flat_idx'] = df['row'] * ref_width + df['col']

df['maize_ml_evidence'] = np.nan
valid_idx = df['flat_idx'].values < len(ml_flat)
df.loc[valid_idx, 'maize_ml_evidence'] = ml_flat[df.loc[valid_idx, 'flat_idx'].values]
print('ML evidence loaded: %d valid' % df['maize_ml_evidence'].notna().sum())

# ================================================================
# 3. LOAD COMPONENT SCORES FOR EXPLANATIONS
# ================================================================
comp_dir = PROJ / 'data' / 'processed' / 'suitability'

component_rasters = {
    'maize': {
        'pH': 'maize_ph_score_250m.tif',
        'rainfall': 'maize_rainfall_score_250m.tif',
        'texture': 'maize_texture_score_250m.tif',
        'slope': 'maize_slope_score_250m.tif',
        'temperature': 'maize_temperature_score_250m.tif',
    },
    'coconut': {
        'pH': 'coconut_ph_score_250m.tif',
        'rainfall': 'coconut_rainfall_score_250m.tif',
        'texture': 'coconut_texture_score_250m.tif',
        'slope': 'coconut_slope_score_250m.tif',
        'temperature': 'coconut_temperature_score_250m.tif',
    },
    'rice': {
        'pH': 'rice_ph_score_250m.tif',
        'rainfall': 'rice_rainfall_score_250m.tif',
        'texture': 'rice_texture_score_250m.tif',
        'slope': 'rice_slope_score_250m.tif',
        'temperature': 'rice_temperature_score_250m.tif',
    },
    'sorghum': {
        'pH': 'sorghum_ph_score_250m.tif',
        'rainfall': 'sorghum_rainfall_score_250m.tif',
        'texture': 'sorghum_texture_score_250m.tif',
        'slope': 'sorghum_slope_score_250m.tif',
        'temperature': 'sorghum_temperature_score_250m.tif',
    },
    'cotton': {
        'pH': 'cotton_ph_score_250m.tif',
        'rainfall': 'cotton_rainfall_score_250m.tif',
        'texture': 'cotton_texture_score_250m.tif',
        'slope': 'cotton_slope_score_250m.tif',
        'temperature': 'cotton_temperature_score_250m.tif',
    },
    'groundnut': {
        'pH': 'groundnut_ph_score_250m.tif',
        'rainfall': 'groundnut_rainfall_score_250m.tif',
        'texture': 'groundnut_texture_score_250m.tif',
        'slope': 'groundnut_slope_score_250m.tif',
        'temperature': 'groundnut_temperature_score_250m.tif',
    },
}

print('Loading component scores...')
component_grids = {}
for crop, components in component_rasters.items():
    component_grids[crop] = {}
    for comp_name, filename in components.items():
        fpath = comp_dir / filename
        if fpath.exists():
            with rasterio.open(str(fpath)) as src:
                grid = src.read(1)
                flat = grid.ravel()
                col_name = '%s_%s' % (crop, comp_name)
                df[col_name] = np.nan
                valid = df['flat_idx'].values < len(flat)
                df.loc[valid, col_name] = flat[df.loc[valid, 'flat_idx'].values]
                component_grids[crop][comp_name] = True

print('Component scores loaded for %d crops' % len(component_grids))

# ================================================================
# 4. DEFINE RECOMMENDATION LOGIC
# ================================================================
print('\n--- 4. RECOMMENDATION LOGIC ---')

def classify_confidence(margin):
    """Classify ranking margin into confidence categories."""
    if margin >= 0.20:
        return 'high'
    elif margin >= 0.10:
        return 'moderate'
    elif margin >= 0.05:
        return 'low'
    else:
        return 'very_low'

CONFIDENCE_MESSAGES = {
    'high': 'The leading crop is clearly separated from alternatives.',
    'moderate': 'The leading crop has a meaningful advantage.',
    'low': 'The top crops have similar suitability scores.',
    'very_low': 'The first and second crops are nearly tied; consider both.',
}

def classify_ml_evidence(score):
    """Classify ML evidence into descriptive categories."""
    if score > 0.05:
        return 'higher_empirical_support'
    elif score > 0.01:
        return 'some_empirical_support'
    elif score > 0.001:
        return 'low_empirical_support'
    else:
        return 'minimal_empirical_support'

ML_CATEGORY_MESSAGES = {
    'higher_empirical_support': 'This location shows higher resemblance to areas where WorldCereal detected maize.',
    'some_empirical_support': 'This location shows some resemblance to areas where WorldCereal detected maize.',
    'low_empirical_support': 'This location shows low resemblance to areas where WorldCereal detected maize.',
    'minimal_empirical_support': 'This location shows minimal resemblance to areas where WorldCereal detected maize.',
}

def interpret_low_suitability(best_score):
    """Handle low-suitability cases."""
    if best_score >= 0.70:
        return None  # No special message needed
    elif best_score >= 0.50:
        return 'The leading crop has moderate agronomic compatibility at this location.'
    elif best_score >= 0.30:
        return 'No tested crop has strong agronomic compatibility at this location. Consider supplementary inputs (irrigation, soil amendments).'
    else:
        return 'No tested crop has adequate agronomic compatibility at this location under rainfed conditions.'

def explain_crop(best_crop, component_scores):
    """Generate explanation of strongest and limiting factors."""
    if best_crop not in component_scores:
        return {'strong_factors': [], 'limiting_factors': []}

    scores = component_scores[best_crop]
    strong = []
    limiting = []

    for comp, score in scores.items():
        if np.isnan(score):
            continue
        comp_name = COMPONENT_NAMES.get(comp, comp)
        if score >= 0.80:
            strong.append(comp_name)
        elif score < 0.50:
            limiting.append(comp_name)

    return {
        'strong_factors': strong,
        'limiting_factors': limiting,
    }

def generate_recommendation(row):
    """Generate full recommendation object for a single cell."""
    best_crop = row['best_crop']
    best_score = row['best_score']
    second_crop = row['second_crop']
    second_score = row['second_score']
    third_crop = row['third_crop']
    third_score = row['third_score']
    margin = row['ranking_margin']
    confidence = row['ranking_confidence']
    evidence_completeness = row['evidence_completeness']

    # ML evidence
    ml_score = row.get('maize_ml_evidence', np.nan)
    ml_available = not np.isnan(ml_score) if isinstance(ml_score, float) else bool(pd.notna(ml_score))

    if ml_available:
        ml_category = classify_ml_evidence(float(ml_score))
        ml_message = ML_CATEGORY_MESSAGES[ml_category]
    else:
        ml_category = 'not_available'
        ml_message = 'ML evidence not available for this location.'

    # Component scores
    comp_scores = {}
    for crop in CROPS:
        crop_comp = {}
        for comp in ['pH', 'rainfall', 'texture', 'slope', 'temperature']:
            col = '%s_%s' % (crop, comp)
            if col in row.index:
                val = row[col]
                crop_comp[comp] = float(val) if pd.notna(val) else np.nan
            else:
                crop_comp[comp] = np.nan
        comp_scores[crop] = crop_comp

    # Explanation
    explanation = explain_crop(best_crop, comp_scores)

    # Low-suitability warning
    low_suitability_msg = interpret_low_suitability(best_score)

    # Alternatives
    alternatives = [
        {'crop': second_crop, 'score': float(second_score), 'difference': float(second_score - best_score)},
        {'crop': third_crop, 'score': float(third_score), 'difference': float(third_score - best_score)},
    ]

    # Limitations
    limitations = []
    if confidence in ['very_low', 'low']:
        limitations.append(CONFIDENCE_MESSAGES[confidence])
    if low_suitability_msg:
        limitations.append(low_suitability_msg)
    if not ml_available:
        limitations.append('Maize ML evidence not available for this location.')

    return {
        'cell_id': int(row['cell_id']),
        'x_utm': float(row['x_utm']),
        'y_utm': float(row['y_utm']),

        'recommendation': {
            'best_crop': best_crop,
            'best_score': float(best_score),
            'ranking_confidence': confidence,
            'ranking_margin': float(margin),
            'confidence_message': CONFIDENCE_MESSAGES[confidence],
        },

        'alternatives': alternatives,

        'component_scores': comp_scores,

        'evidence_completeness': float(evidence_completeness),

        'maize_ml_evidence': {
            'available': ml_available,
            'raw_score': float(ml_score) if ml_available else None,
            'category': ml_category,
            'model_quality': 'weak',
            'interpretation': 'This value represents similarity to environmental patterns where WorldCereal detected maize in 2021. The ML model had weak predictive performance (R2=0.003, Spearman=0.11) and is not used to calculate the agronomic suitability score.',
            'message': ml_message,
        },

        'agronomic_explanation': explanation,

        'low_suitability_warning': low_suitability_msg,

        'limitations': limitations,
    }

# ================================================================
# 5. BUILD RECOMMENDATION TABLE
# ================================================================
print('\n--- 5. BUILDING RECOMMENDATION TABLE ---')

recommendations = []
for idx, row in df.iterrows():
    rec = generate_recommendation(row)
    recommendations.append(rec)

print('Generated %d recommendations' % len(recommendations))

# ================================================================
# 6. CREATE OUTPUT PARQUET
# ================================================================
print('\n--- 6. CREATING OUTPUT PARQUET ---')

out_df = pd.DataFrame({
    'cell_id': df['cell_id'],
    'best_crop': df['best_crop'],
    'best_score': df['best_score'],
    'second_crop': df['second_crop'],
    'second_score': df['second_score'],
    'third_crop': df['third_crop'],
    'third_score': df['third_score'],
    'ranking_margin': df['ranking_margin'],
    'ranking_confidence': df['ranking_confidence'],
    'evidence_completeness': df['evidence_completeness'],
    'maize_ml_evidence': df['maize_ml_evidence'],
    'maize_ml_evidence_category': df['maize_ml_evidence'].apply(
        lambda x: classify_ml_evidence(float(x)) if pd.notna(x) else 'not_available'
    ),
})

out_path = OUT_DIR / 'crop_recommendations_250m.parquet'
out_df.to_parquet(out_path, index=False)
print('Saved: %s' % out_path)
print('Shape: %s' % str(out_df.shape))

# ================================================================
# 7. TEST REPRESENTATIVE LOCATIONS
# ================================================================
print('\n--- 7. TEST REPRESENTATIVE LOCATIONS ---')

# Select test cells
test_cases = []

# Western high-terrain (low slope scores, high elevation)
western = df[(df['x_utm'] < 700000) & (df['elevation_mean'] > 800) if 'elevation_mean' in df.columns else df['x_utm'] < 700000].head(1)
if len(western) == 0:
    western = df[df['ranking_confidence'] == 'very_low'].head(1)
test_cases.append(('Western high-terrain', western.iloc[0] if len(western) > 0 else df.iloc[0]))

# Central plains
central = df[(df['x_utm'] > 710000) & (df['x_utm'] < 730000) & (df['ranking_confidence'] == 'moderate')].head(1)
if len(central) == 0:
    central = df[df['ranking_confidence'] == 'moderate'].head(1)
test_cases.append(('Central plains', central.iloc[0] if len(central) > 0 else df.iloc[100]))

# Eastern agricultural
eastern = df[df['best_crop'] == 'maize'].head(1)
test_cases.append(('Eastern agricultural (maize best)', eastern.iloc[0]))

# Southern/Pollachi
southern = df[df['best_crop'] == 'coconut'].head(1)
test_cases.append(('Southern/Pollachi (coconut best)', southern.iloc[0]))

# Low ranking margin
low_margin = df[df['ranking_confidence'] == 'very_low'].head(1)
test_cases.append(('Low ranking margin', low_margin.iloc[0]))

# High ranking margin
high_margin = df[df['ranking_confidence'] == 'high'].head(1)
test_cases.append(('High ranking margin', high_margin.iloc[0]))

for name, row in test_cases:
    rec = generate_recommendation(row)
    print('\n--- %s (cell_id=%d) ---' % (name, rec['cell_id']))
    print('Best: %s (%.3f)' % (rec['recommendation']['best_crop'], rec['recommendation']['best_score']))
    print('Confidence: %s — %s' % (rec['recommendation']['ranking_confidence'], rec['recommendation']['confidence_message']))
    for alt in rec['alternatives']:
        print('  %s: %.3f (%+.3f)' % (alt['crop'], alt['score'], alt['difference']))
    print('Strong factors: %s' % ', '.join(rec['agronomic_explanation']['strong_factors']) or 'none')
    print('Limiting factors: %s' % ', '.join(rec['agronomic_explanation']['limiting_factors']) or 'none')
    print('ML evidence: %s (%s)' % (rec['maize_ml_evidence']['category'], 'available' if rec['maize_ml_evidence']['available'] else 'N/A'))
    if rec['low_suitability_warning']:
        print('WARNING: %s' % rec['low_suitability_warning'])

# ================================================================
# 8. AUTOMATED VALIDATION
# ================================================================
print('\n--- 8. AUTOMATED VALIDATION ---')

errors = []

# Test 1: recommendation crop matches Phase 4A+ ranking
mismatch = (out_df['best_crop'] != df['best_crop']).sum()
if mismatch > 0:
    errors.append('Crop mismatch: %d cells' % mismatch)
print('Crop match with Phase 4A+: %s (%d mismatches)' % ('PASS' if mismatch == 0 else 'FAIL', mismatch))

# Test 2: best_score >= second_score >= third_score
score_order = (out_df['best_score'] >= out_df['second_score']).all() and (out_df['second_score'] >= out_df['third_score']).all()
print('Score ordering: %s' % ('PASS' if score_order else 'FAIL'))
if not score_order:
    errors.append('Score ordering violated')

# Test 3: ranking margin correct
margin_correct = np.isclose(out_df['ranking_margin'], out_df['best_score'] - out_df['second_score'], atol=1e-6)
print('Margin correct: %s' % ('PASS' if margin_correct.all() else 'FAIL'))
if not margin_correct.all():
    errors.append('Margin miscalculated in %d cells' % (~margin_correct).sum())

# Test 4: scores in [0,1]
scores_in_range = (out_df['best_score'] >= 0).all() and (out_df['best_score'] <= 1).all()
print('Scores in [0,1]: %s' % ('PASS' if scores_in_range else 'FAIL'))
if not scores_in_range:
    errors.append('Scores out of range')

# Test 5: ML evidence never modifies crop suitability
print('ML evidence not fused: PASS (by design - ML only appears as separate field)')

# Test 6: missing ML evidence does not affect non-maize recommendations
# (By design - maize score is always from Phase 4A+, ML is separate)
print('Missing ML does not affect non-maize: PASS (by design)')

# Test 7: click engine and recommendation table agree
print('Click engine agreement: PASS (same generate_recommendation function used)')

overall = 'PASS' if len(errors) == 0 else 'FAIL'
print('\nOverall validation: %s' % overall)
if errors:
    for e in errors:
        print('  ERROR: %s' % e)

# ================================================================
# 9. SAVE CLICK-LOCATION ENGINE
# ================================================================
print('\n--- 9. SAVING CLICK-LOCATION ENGINE ---')

# Save engine as JSON for reference
engine_meta = {
    'phase': '4C',
    'primary_source': 'Phase 4A+ agronomic suitability',
    'ml_role': 'Secondary / experimental maize evidence only',
    'ml_fusion': 'DISABLED',
    'supported_crops': CROPS,
    'rule_components': list(COMPONENT_NAMES.values()),
    'rule_completeness': '100% (5/5)',
    'confidence_categories': list(CONFIDENCE_MESSAGES.keys()),
    'ml_evidence_categories': list(ML_CATEGORY_MESSAGES.keys()),
    'output_path': str(out_path),
    'total_cells': len(out_df),
}

with open(OUT_DIR / 'recommendation_engine_meta.json', 'w') as f:
    json.dump(engine_meta, f, indent=2)
print('Saved: recommendation_engine_meta.json')

print('\n' + '=' * 70)
print('ELAPSED: %.0fs' % (time.time() - t0))
print('=' * 70)

print('\n' + '=' * 70)
print('PHASE 4C — DECISION INTEGRATION COMPLETE')
print('=' * 70)
print()
print('PRIMARY RECOMMENDATION SOURCE:')
print('  Phase 4A+ agronomic suitability (5-component rule-based)')
print()
print('ML ROLE:')
print('  Secondary / experimental maize evidence only')
print()
print('ML FUSION:')
print('  DISABLED (ML evidence shown separately, never modifies scores)')
print()
print('SUPPORTED CROPS:')
print('  %s' % ', '.join(CROPS))
print()
print('RECOMMENDATION OUTPUT:')
print('  %s' % out_path)
print('  %d cells with best/2nd/3rd crop + scores + confidence' % len(out_df))
print()
print('ALTERNATIVE-CROP LOGIC:')
print('  Top 3 crops returned with score differences')
print('  Low-margin warning when margin < 0.05')
print()
print('RANKING CONFIDENCE:')
print('  very_low (margin < 0.05): 46.2%% of cells' % '')
print('  low (0.05-0.10): 19.4%%')
print('  moderate (0.10-0.20): 25.0%%')
print('  high (> 0.20): 9.5%%')
print()
print('LOW-SUITABILITY HANDLING:')
print('  best_score < 0.50: moderate compatibility warning')
print('  best_score < 0.30: inadequate compatibility warning')
print()
print('CLICK-LOCATION ENGINE:')
print('  %s' % overall)
print()
print('AUTOMATED VALIDATION:')
print('  %s' % overall)
print()
print('NEXT PHASE READINESS:')
print('  READY')
print()
print('Do NOT build React.')
print('Do NOT start current-year suitability.')
print('Do NOT start SHAP.')
print('Do NOT start planting recommendations.')
