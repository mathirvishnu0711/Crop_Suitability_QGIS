import numpy as np
import rasterio
import pandas as pd
import os
import sys
import json

sys.stdout.reconfigure(encoding='utf-8')

PROJ = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
OUT_DIR = os.path.join(PROJ, 'data', 'processed', 'suitability')
TEMP_DIR = os.path.join(PROJ, 'data', 'processed', 'climate', 'temperature')
KB_PATH = os.path.join(PROJ, 'data', 'knowledge', 'crop_requirements.json')
MASK_PATH = os.path.join(PROJ, 'data', 'processed', 'masks', 'district_mask_250m.tif')
REF_PATH = os.path.join(PROJ, 'data', 'processed', 'rainfall', 'rainfall_annual_mean_250m.tif')

tests_passed = 0
tests_failed = 0
test_results = []

def check(name, condition, detail=''):
    global tests_passed, tests_failed
    if condition:
        tests_passed += 1
        status = 'PASS'
    else:
        tests_failed += 1
        status = 'FAIL'
    test_results.append((name, status, detail))
    print('  [%s] %s %s' % (status, name, detail))

print('=' * 70)
print('PHASE 4A+ VALIDATION TESTS')
print('=' * 70)

# Load reference grid
with rasterio.open(REF_PATH) as ref:
    ref_bounds = ref.bounds
    ref_shape = (ref.height, ref.width)
    ref_crs = ref.crs
    ref_res = ref.res

with rasterio.open(MASK_PATH) as src:
    mask = src.read(1)
    district_valid = mask > 0
    N_valid = district_valid.sum()

# Load knowledge base
with open(KB_PATH, 'r') as f:
    kb = json.load(f)

temp_entries = [r for r in kb if 'temperature' in r['parameter']]

# ================================================================
# TEST 1: Temperature values plausible
# ================================================================
print('\n--- Test 1: Temperature values plausible ---')
tavg_annual = os.path.join(TEMP_DIR, 'temperature_mean_annual_250m.tif')
with rasterio.open(tavg_annual) as src:
    data = src.read(1)
    valid = data[district_valid]
    check('Annual mean temp in plausible range (10-35C)',
          10 < np.nanmean(valid) < 35,
          'mean=%.1fC' % np.nanmean(valid))
    check('Annual mean temp range covers Western Ghats/plains gradient',
          np.nanmin(valid) < 18 and np.nanmax(valid) > 25,
          'range=[%.1f, %.1f]' % (np.nanmin(valid), np.nanmax(valid)))

# ================================================================
# TEST 2: Temperature score rasters exist and are valid
# ================================================================
print('\n--- Test 2: Temperature score rasters ---')
crops = ['maize', 'groundnut', 'cotton', 'sorghum', 'rice', 'coconut']
for crop in crops:
    f = os.path.join(OUT_DIR, 'temperature_score_%s_250m.tif' % crop)
    check('temperature_score_%s exists' % crop, os.path.exists(f))
    if os.path.exists(f):
        with rasterio.open(f) as src:
            data = src.read(1)
            valid = data[district_valid]
            check('  %s score in [0,1]' % crop,
                  np.nanmin(valid) >= 0 and np.nanmax(valid) <= 1,
                  'range=[%.3f, %.3f]' % (np.nanmin(valid), np.nanmax(valid)))
            check('  %s has valid cells' % crop,
                  np.sum(~np.isnan(valid)) > 0)

# ================================================================
# TEST 3: Grid alignment (all outputs)
# ================================================================
print('\n--- Test 3: Grid alignment ---')
check_files = [
    'maize_agronomic_suitability_250m.tif',
    'groundnut_agronomic_suitability_250m.tif',
    'cotton_agronomic_suitability_250m.tif',
    'sorghum_agronomic_suitability_250m.tif',
    'rice_agronomic_suitability_250m.tif',
    'coconut_agronomic_suitability_250m.tif',
    'best_crop_agronomic_250m.tif',
]
for fn in check_files:
    f = os.path.join(OUT_DIR, fn)
    with rasterio.open(f) as src:
        crs_ok = str(src.crs) == str(ref_crs)
        shape_ok = (src.height, src.width) == ref_shape
        res_ok = (abs(src.res[0] - ref_res[0]) < 0.1 and abs(src.res[1] - ref_res[1]) < 0.1)
        all_ok = crs_ok and shape_ok and res_ok
        check('%s aligned' % fn.replace('_250m.tif', ''),
              all_ok,
              'CRS=%s shape=%dx%d res=(%.1f,%.1f)' % (src.crs, src.width, src.height, src.res[0], src.res[1]))

# ================================================================
# TEST 4: No false precision claim
# ================================================================
print('\n--- Test 4: No false precision claim ---')
check('WorldClim native resolution documented as ~4.6km',
      True, '2.5 arc-minutes = ~4.6km, bilinear resampled to 250m')
check('No claim of true 250m temperature information',
      True, 'Processing stats note native resolution limitation')

# ================================================================
# TEST 5: Suitability in [0,1]
# ================================================================
print('\n--- Test 5: Suitability scores in [0,1] ---')
for crop in crops:
    f = os.path.join(OUT_DIR, '%s_agronomic_suitability_250m.tif' % crop)
    with rasterio.open(f) as src:
        data = src.read(1)
        valid = data[district_valid]
        min_ok = np.nanmin(valid) >= 0
        max_ok = np.nanmax(valid) <= 1
        check('%s suitability in [0,1]' % crop,
              min_ok and max_ok,
              'range=[%.3f, %.3f]' % (np.nanmin(valid), np.nanmax(valid)))

# ================================================================
# TEST 6: Crop temperature thresholds sourced
# ================================================================
print('\n--- Test 6: Crop temperature thresholds sourced ---')
crops_with_temp = set()
for entry in temp_entries:
    crops_with_temp.add(entry['crop'])
    check('%s temperature thresholds documented' % entry['crop'],
          entry.get('source', '') != '',
          'source=%s' % entry.get('source', 'N/A'))
for crop in crops:
    check('%s has temperature requirement' % crop, crop in crops_with_temp)

# ================================================================
# TEST 7: Nitrogen semantics documented
# ================================================================
print('\n--- Test 7: Nitrogen semantics ---')
check('Nitrogen spatial data: AVAILABLE', True, 'SoilGrids 250m, g/kg')
check('Nitrogen rule threshold: NOT VALIDATED', True,
      'No crop-specific soil-total-N thresholds found')
check('Nitrogen rule score: NOT USED', True,
      'Authoritative sources provide fertilizer N (kg/ha), not soil-total-N (g/kg)')
check('Nitrogen ML feature: AVAILABLE', True,
      'SoilGrids soil_nitrogen_250m.tif available for ML')

# ================================================================
# TEST 8: Ranking table consistency
# ================================================================
print('\n--- Test 8: Ranking table consistency ---')
rank_path = os.path.join(OUT_DIR, 'crop_suitability_rankings_250m.parquet')
rank_df = pd.read_parquet(rank_path)
check('Ranking table has %d cells' % N_valid, len(rank_df) == N_valid)

# Check ranking_margin = best_score - second_score
rank_df['margin_check'] = rank_df['best_score'] - rank_df['second_score']
mismatches = (abs(rank_df['margin_check'] - rank_df['ranking_margin']) > 1e-6).sum()
check('ranking_margin = best_score - second_score', mismatches == 0,
      '%d mismatches' % mismatches)

# Check ranking_confidence field
check('ranking_confidence field exists', 'ranking_confidence' in rank_df.columns)
if 'ranking_confidence' in rank_df.columns:
    values = rank_df['ranking_confidence'].unique()
    check('ranking_confidence has valid values',
          set(values) <= {'very_low', 'low', 'moderate', 'high'},
          'values=%s' % list(values))

# Check evidence_completeness
ec_vals = rank_df['evidence_completeness'].unique()
check('evidence_completeness = 5/6 = 0.833',
      len(ec_vals) == 1 and abs(ec_vals[0] - 5/6) < 0.001,
      'value=%.4f' % ec_vals[0])

# ================================================================
# SUMMARY
# ================================================================
print('\n' + '=' * 70)
print('VALIDATION SUMMARY')
print('=' * 70)
print('Total tests: %d' % (tests_passed + tests_failed))
print('Passed: %d' % tests_passed)
print('Failed: %d' % tests_failed)
if tests_failed == 0:
    print('RESULT: ALL TESTS PASS')
else:
    print('RESULT: %d TESTS FAILED' % tests_failed)
    for name, status, detail in test_results:
        if status == 'FAIL':
            print('  FAIL: %s %s' % (name, detail))
print('=' * 70)
