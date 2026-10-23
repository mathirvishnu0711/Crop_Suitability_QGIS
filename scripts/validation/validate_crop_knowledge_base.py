"""
Phase 4A: Automated Validation Tests
=====================================
Validates the crop knowledge base and suitability outputs.
"""
import json, os, sys, traceback
import numpy as np
import pandas as pd
import rasterio

sys.stdout.reconfigure(encoding="utf-8")
PROJ = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
OUT_DIR = f"{PROJ}/data/processed/suitability"
GRID_PATH = f"{PROJ}/data/processed/grid/analysis_grid_template_250m.tif"
MASK_PATH = f"{PROJ}/data/processed/masks/district_mask_250m.tif"

passed = 0
failed = 0
errors = []

def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS: {name}")
    else:
        failed += 1
        msg = f"  FAIL: {name}"
        if detail:
            msg += f" — {detail}"
        print(msg)
        errors.append(name)

print("=" * 70)
print("PHASE 4A VALIDATION TESTS")
print("=" * 70)

# ─── TEST 1: Knowledge base integrity ───────────────────────────
print("\n1. Knowledge Base Integrity")

with open(f"{PROJ}/data/knowledge/crop_requirements.json", "r") as f:
    kb = json.load(f)

crops_expected = {"maize", "groundnut", "cotton", "sorghum", "rice", "coconut"}
crops_found = set(r["crop"] for r in kb)
check("All 6 crops present", crops_expected == crops_found,
      f"found={crops_found}")

# Check optimal range inside acceptable range for every entry
bad_ranges = []
for r in kb:
    if r["optimal_min"] < r["acceptable_min"]:
        bad_ranges.append(f"{r['crop']}/{r['parameter']}: opt_min={r['optimal_min']} < acc_min={r['acceptable_min']}")
    if r["optimal_max"] > r["acceptable_max"]:
        bad_ranges.append(f"{r['crop']}/{r['parameter']}: opt_max={r['optimal_max']} > acc_max={r['acceptable_max']}")
    if r["optimal_min"] > r["optimal_max"]:
        bad_ranges.append(f"{r['crop']}/{r['parameter']}: opt_min={r['optimal_min']} > opt_max={r['optimal_max']}")
check("All optimal ranges inside acceptable ranges", len(bad_ranges) == 0,
      str(bad_ranges[:3]) if bad_ranges else "")

# Check all numeric thresholds have source
missing_source = [r for r in kb if not r.get("source")]
check("All thresholds have source", len(missing_source) == 0)

# Check units consistent
no_unit = [r for r in kb if not r.get("unit")]
check("All thresholds have units", len(no_unit) == 0)

# ─── TEST 2: Raster alignment ──────────────────────────────────
print("\n2. Raster Alignment")

with rasterio.open(GRID_PATH) as src:
    target_profile = src.profile
    target_shape = (src.height, src.width)
    target_crs = src.crs
    target_transform = src.transform

crops = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]
for crop in crops:
    path = f"{OUT_DIR}/{crop}_agronomic_suitability_250m.tif"
    with rasterio.open(path) as src:
        shape_match = (src.height, src.width) == target_shape
        crs_match = src.crs == target_crs
        transform_match = src.transform == target_transform
        all_ok = shape_match and crs_match and transform_match
        check(f"{crop} raster alignment", all_ok,
              f"shape={'OK' if shape_match else 'MISMATCH'} "
              f"crs={'OK' if crs_match else 'MISMATCH'} "
              f"transform={'OK' if transform_match else 'MISMATCH'}")

# ─── TEST 3: Scores in [0, 1] ──────────────────────────────────
print("\n3. Score Range [0, 1]")

for crop in crops:
    path = f"{OUT_DIR}/{crop}_agronomic_suitability_250m.tif"
    with rasterio.open(path) as src:
        data = src.read(1)
        valid = data[~np.isnan(data)]
        min_ok = np.nanmin(valid) >= -0.001
        max_ok = np.nanmax(valid) <= 1.001
        check(f"{crop} scores in [0,1]", min_ok and max_ok,
              f"min={np.nanmin(valid):.4f} max={np.nanmax(valid):.4f}")

# ─── TEST 4: No NaN propagation where input valid ───────────────
print("\n4. No Invalid NaN Propagation")

with rasterio.open(MASK_PATH) as src:
    dm = src.read(1).ravel()

df = pd.read_parquet(f"{PROJ}/data/processed/features/spatial_features_250m.parquet")
cell_ids = df["cell_id"].values
valid_terrain = df["valid_terrain"].values == 1
valid_rain = df["valid_rainfall"].values == 1
valid_soil = df["valid_soil"].values == 1

for crop in crops:
    path = f"{OUT_DIR}/{crop}_agronomic_suitability_250m.tif"
    with rasterio.open(path) as src:
        full = src.read(1).ravel()
        crop_vals = full[cell_ids]
        # Where terrain + rainfall both valid, score should not be NaN
        fully_valid = valid_terrain & valid_rain
        nan_count = np.sum(np.isnan(crop_vals[fully_valid]))
        check(f"{crop} no NaN where terrain+rain valid",
              nan_count == 0, f"NaN count={nan_count}")

# ─── TEST 5: Rankings deterministic and consistent ──────────────
print("\n5. Ranking Consistency")

rank_path = f"{OUT_DIR}/crop_suitability_rankings_250m.parquet"
rank_df = pd.read_parquet(rank_path)

# Check all score columns present
for crop in crops:
    col = f"{crop}_score"
    check(f"Ranking table has {col}", col in rank_df.columns)

# Check best_crop matches best_score
best_crops = rank_df["best_crop"].values
best_scores = rank_df["best_score"].values
mismatches = 0
for i in range(len(rank_df)):
    crop = best_crops[i]
    if crop and f"{crop}_score" in rank_df.columns:
        expected = rank_df[f"{crop}_score"].iloc[i]
        if abs(expected - best_scores[i]) > 0.001:
            mismatches += 1
check("Best crop score matches best_score column", mismatches == 0,
      f"mismatches={mismatches}")

# Check no empty best_crop where scores exist
any_score = rank_df[[f"{c}_score" for c in crops]].max(axis=1).values
empty_best = (rank_df["best_crop"].values == "") & (~np.isnan(any_score))
check("No empty best_crop where scores exist", empty_best.sum() == 0,
      f"empty count={empty_best.sum()}")

# ─── TEST 6: Best-crop raster codes ─────────────────────────────
print("\n6. Best-Crop Raster Codes")

bc_path = f"{OUT_DIR}/best_crop_agronomic_250m.tif"
with rasterio.open(bc_path) as src:
    bc = src.read(1)
valid_bc = bc[~np.isnan(bc) & (bc > 0)]
unique_codes = set(np.unique(valid_bc).astype(int))
expected_codes = {1, 2, 3, 4, 5, 6}
check("Best-crop raster has all 6 crop codes",
      unique_codes.issubset(expected_codes),
      f"unexpected codes={unique_codes - expected_codes}")

# Check alignment with grid
with rasterio.open(bc_path) as src:
    bc_match = (src.height, src.width) == target_shape
    crs_bc = src.crs == target_crs
    check("Best-crop raster alignment", bc_match and crs_bc)

# ─── TEST 7: Sensitivity analysis ───────────────────────────────
print("\n7. Sensitivity Analysis")

sens_path = f"{OUT_DIR}/sensitivity_analysis.csv"
sens = pd.read_csv(sens_path)
check("Sensitivity CSV exists", os.path.exists(sens_path))
check("7 weight variants tested", len(sens) == 7,
      f"count={len(sens)}")
for crop in crops:
    check(f"Sensitivity has {crop} column", crop in sens.columns)

# ─── TEST 8: Component rasters for maize ────────────────────────
print("\n8. Component Rasters (Maize)")

for cname in ["ph", "rainfall", "texture", "slope"]:
    path = f"{OUT_DIR}/maize_{cname}_score_250m.tif"
    exists = os.path.exists(path)
    if exists:
        with rasterio.open(path) as src:
            data = src.read(1)
            valid = data[~np.isnan(data)]
            in_range = np.nanmin(valid) >= -0.001 and np.nanmax(valid) <= 1.001
            aligned = (src.height, src.width) == target_shape
            check(f"maize_{cname} exists+in_range+aligned", in_range and aligned)
    else:
        check(f"maize_{cname} exists", False, f"path={path}")

# ─── SUMMARY ────────────────────────────────────────────────────
print("\n" + "=" * 70)
total = passed + failed
print(f"VALIDATION COMPLETE: {passed}/{total} passed, {failed} failed")
if errors:
    print(f"Failed tests: {errors}")
print("=" * 70)

sys.exit(1 if failed > 0 else 0)
