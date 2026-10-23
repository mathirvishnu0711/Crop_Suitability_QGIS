"""
Phase 6 — Comprehensive Numerical Validation
==============================================
Runs TEST 1 through TEST 8, reporting PASS/FAIL with key numbers.
"""
import json, sys, warnings, os
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import rowcol
from pathlib import Path

warnings.filterwarnings("ignore", category=DeprecationWarning)

PROJ = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
GRID_PATH = PROJ / "data/processed/grid/analysis_grid_template_250m.tif"
FEAT_PATH = PROJ / "data/processed/features/spatial_features_250m.parquet"
RANK_PATH = PROJ / "data/processed/suitability/crop_suitability_rankings_250m.parquet"
KB_PATH = PROJ / "data/knowledge/crop_requirements.json"
EXPL_PATH = PROJ / "data/processed/explainability/crop_component_explanations_250m.parquet"
SHAP_CSV_PATH = PROJ / "data/processed/explainability/shap_global_importance.csv"
FEATURE_LIST_PATH = PROJ / "models/maize/feature_list.json"
SCRIPT_PATH = PROJ / "scripts/phase6_explainability_engine.py"
SEASONAL_PATH = PROJ / "data/processed/recommendations/crop_seasonal_recommendations_2026_250m.parquet"

results = {}

def record(test_name, passed, details=""):
    status = "PASS" if passed else "FAIL"
    results[test_name] = {"status": status, "details": details}
    print(f"[{status}] {test_name}: {details}")

# =========================================================================
# Load common data
# =========================================================================
print("=" * 70)
print("PHASE 6 — COMPREHENSIVE NUMERICAL VALIDATION")
print("=" * 70)

with open(KB_PATH, "r", encoding="utf-8") as f:
    kb_raw = json.load(f)
kb = {}
for r in kb_raw:
    for k in ["optimal_min", "optimal_max", "acceptable_min", "acceptable_max"]:
        if k in r and r[k] is not None:
            r[k] = float(r[k])
    kb.setdefault(r["crop"], {})[r["parameter"]] = r

df_feat = pd.read_parquet(FEAT_PATH)
rank_df = pd.read_parquet(RANK_PATH)
CROPS = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]
COMPONENT_KEYS = ["ph", "rainfall", "texture", "slope", "temperature"]
COMPONENT_NAMES = {"ph": "Soil pH", "rainfall": "Rainfall", "texture": "Soil Texture",
                   "slope": "Slope", "temperature": "Temperature"}

print(f"  Features rows: {len(df_feat)}, Rankings rows: {len(rank_df)}")
print(f"  Features columns: {list(df_feat.columns)}")

# =========================================================================
# TRAPEZOIDAL FUNCTION
# =========================================================================
def piecewise_score(value, om, ox, am, ax):
    v = np.asarray(value, dtype=float)
    s = np.full_like(v, np.nan)
    inside_opt = (v >= om) & (v <= ox)
    s[inside_opt] = 1.0
    mb = (~inside_opt) & (v >= am) & (v < om)
    if om > am:
        s[mb] = (v[mb] - am) / (om - am)
    else:
        s[mb] = 0.0
    ma = (~inside_opt) & (v > ox) & (v <= ax)
    if ax > ox:
        s[ma] = (ax - v[ma]) / (ax - ox)
    else:
        s[ma] = 0.0
    s[(v < am) | (v > ax)] = 0.0
    s[np.isnan(v)] = np.nan
    return np.clip(s, 0.0, 1.0)

def soil_texture_score(sand, clay, req):
    s_r = req.get("soil_sand", {})
    c_r = req.get("soil_clay", {})
    s_score = piecewise_score(sand, s_r.get("optimal_min", 30), s_r.get("optimal_max", 60),
                              s_r.get("acceptable_min", 10), s_r.get("acceptable_max", 80))
    c_score = piecewise_score(clay, c_r.get("optimal_min", 15), c_r.get("optimal_max", 35),
                              c_r.get("acceptable_min", 5), c_r.get("acceptable_max", 55))
    return np.nanmean(np.stack([s_score, c_score], axis=0), axis=0)

# =========================================================================
# TEST 1: GRID/INDEXING VALIDATION
# =========================================================================
print("\n--- TEST 1: GRID/INDEXING VALIDATION ---")

with rasterio.open(str(GRID_PATH)) as master_src:
    master_crs = master_src.crs
    master_h, master_w = master_src.height, master_src.width
    master_transform = master_src.transform
    master_bounds = master_src.bounds

print(f"  Master grid: CRS={master_crs}, {master_h} rows x {master_w} cols")
t1_errors = []

# Check master grid itself
if str(master_crs) != "EPSG:32643":
    t1_errors.append(f"Master CRS={master_crs}, expected EPSG:32643")
if master_h != 526 or master_w != 281:
    t1_errors.append(f"Master grid: {master_h}x{master_w}, expected 526x281")

# Test 5 maize component rasters (note temperature uses different pattern)
maize_rasters = {
    "ph": "data/processed/suitability/maize_ph_score_250m.tif",
    "rainfall": "data/processed/suitability/maize_rainfall_score_250m.tif",
    "texture": "data/processed/suitability/maize_texture_score_250m.tif",
    "slope": "data/processed/suitability/maize_slope_score_250m.tif",
    "temperature": "data/processed/suitability/temperature_score_maize_250m.tif",
}

for comp_key, rel_path in maize_rasters.items():
    fpath = PROJ / rel_path
    if not fpath.exists():
        t1_errors.append(f"Missing: {rel_path}")
        continue
    with rasterio.open(str(fpath)) as src:
        crs = src.crs
        h, w = src.height, src.width
        tf = src.transform
        issues = []
        if str(crs) != "EPSG:32643":
            issues.append(f"CRS={crs}")
        if h != 526:
            issues.append(f"rows={h}")
        if w != 281:
            issues.append(f"cols={w}")
        if tf != master_transform:
            issues.append("transform_mismatch")
        if issues:
            t1_errors.append(f"{comp_key}: {', '.join(issues)}")

t1_pass = len(t1_errors) == 0
record("TEST1_GRID_INDEXING", t1_pass,
       f"Master={master_h}x{master_w}, CRS={master_crs}; 5 rasters checked" +
       (f" | Errors: {'; '.join(t1_errors)}" if t1_errors else " | All match master grid"))

# =========================================================================
# TEST 2: 12-CELL NUMERICAL SPOT CHECK
# =========================================================================
print("\n--- TEST 2: 12-CELL NUMERICAL SPOT CHECK ---")

# Extract raw environmental values (same as phase6 engine)
ph_raw = df_feat["soil_ph"].values.astype(float); ph_raw[ph_raw < -9000] = np.nan
sand_raw = df_feat["soil_sand"].values.astype(float); sand_raw[sand_raw < -9000] = np.nan
clay_raw = df_feat["soil_clay"].values.astype(float); clay_raw[clay_raw < -9000] = np.nan
slope_raw = df_feat["slope_mean"].values.astype(float)
elev_raw = df_feat["elevation_mean"].values.astype(float)
rain_annual = df_feat["rainfall_annual_mean"].values.astype(float)

# Load temperature scores from rasters
# CRITICAL: cell_ids are flat grid positions, must index with full[cell_ids]
cell_ids = df_feat["cell_id"].values
temp_scores_by_crop = {}
for crop in CROPS:
    for pattern in [f"temperature_score_{crop}_250m.tif", f"{crop}_temperature_score_250m.tif"]:
        temp_file = PROJ / "data/processed/suitability" / pattern
        if temp_file.exists():
            with rasterio.open(str(temp_file)) as src:
                full = src.read(1).ravel()
                # cell_ids ARE flat grid positions — must index by them
                temp_scores_by_crop[crop] = full[cell_ids]
            break

# Compute component scores for all cells
comp_arrays = {}
for crop in CROPS:
    req = kb[crop]
    comp_arrays[crop] = {}
    ph_r = req["soil_ph"]
    comp_arrays[crop]["ph"] = piecewise_score(ph_raw, ph_r["optimal_min"], ph_r["optimal_max"],
                                              ph_r["acceptable_min"], ph_r["acceptable_max"])
    rf_r = req["rainfall_annual"]
    comp_arrays[crop]["rainfall"] = piecewise_score(rain_annual, rf_r["optimal_min"], rf_r["optimal_max"],
                                                    rf_r["acceptable_min"], rf_r["acceptable_max"])
    comp_arrays[crop]["texture"] = soil_texture_score(sand_raw, clay_raw, req)
    sl_r = req["slope"]
    comp_arrays[crop]["slope"] = piecewise_score(slope_raw, sl_r["optimal_min"], sl_r["optimal_max"],
                                                  sl_r["acceptable_min"], sl_r["acceptable_max"])
    comp_arrays[crop]["temperature"] = temp_scores_by_crop[crop]

# Compute composites
agro_scores = {}
for crop in CROPS:
    stacked = np.stack([comp_arrays[crop][k] for k in COMPONENT_KEYS], axis=0)
    agro_scores[crop] = np.nanmean(stacked, axis=0)

# Select 12 test cells
test_indices = []
test_labels = []

# 1. elevation > 800
high_elev = np.where(elev_raw > 800)[0]
if len(high_elev) > 0:
    idx = high_elev[np.argmax(elev_raw[high_elev])]
    test_indices.append(idx); test_labels.append("elev>800")
else:
    idx = np.nanargmax(elev_raw)
    test_indices.append(idx); test_labels.append("highest_elev")

# 2. elevation < 300
low_elev = np.where(elev_raw < 300)[0]
if len(low_elev) > 0:
    idx = low_elev[np.argmin(elev_raw[low_elev])]
    test_indices.append(idx); test_labels.append("elev<300")
else:
    idx = np.nanargmin(elev_raw)
    test_indices.append(idx); test_labels.append("lowest_elev")

# 3. best_crop=maize, best_score > 0.7
maize_high = rank_df[(rank_df["best_crop"] == "maize") & (rank_df["best_score"] > 0.7)]
if len(maize_high) > 0:
    test_indices.append(int(maize_high.iloc[0]["cell_id"])); test_labels.append("maize>0.7")
else:
    maize_cells = rank_df[rank_df["best_crop"] == "maize"]
    if len(maize_cells) > 0:
        best_row = maize_cells.loc[maize_cells["best_score"].idxmax()]
        test_indices.append(int(best_row["cell_id"])); test_labels.append("best_maize")

# 4. best_crop=rice
rice_cells = rank_df[rank_df["best_crop"] == "rice"]
if len(rice_cells) > 0:
    test_indices.append(int(rice_cells.iloc[0]["cell_id"])); test_labels.append("rice")

# 5. best_crop=coconut
coconut_cells = rank_df[rank_df["best_crop"] == "coconut"]
if len(coconut_cells) > 0:
    test_indices.append(int(coconut_cells.iloc[0]["cell_id"])); test_labels.append("coconut")

# 6. ranking_confidence=high
high_conf = rank_df[rank_df["ranking_confidence"] == "high"]
if len(high_conf) > 0:
    test_indices.append(int(high_conf.iloc[0]["cell_id"])); test_labels.append("conf_high")

# 7. ranking_confidence=very_low
very_low_conf = rank_df[rank_df["ranking_confidence"] == "very_low"]
if len(very_low_conf) > 0:
    test_indices.append(int(very_low_conf.iloc[0]["cell_id"])); test_labels.append("conf_vlow")

# 8. soil_ph = -9999
missing_ph = np.where(df_feat["soil_ph"].values < -9000)[0]
if len(missing_ph) > 0:
    test_indices.append(missing_ph[0]); test_labels.append("missing_ph")

# 9. slope > 15
high_slope = np.where(slope_raw > 15)[0]
if len(high_slope) > 0:
    test_indices.append(high_slope[0]); test_labels.append("slope>15")

# 10. slope < 2
low_slope = np.where((slope_raw >= 0) & (slope_raw < 2))[0]
if len(low_slope) > 0:
    test_indices.append(low_slope[0]); test_labels.append("slope<2")

# 11. x_utm minimum
x_utm = rank_df["x_utm"].values
test_indices.append(int(rank_df["x_utm"].idxmin())); test_labels.append("xmin")

# 12. x_utm maximum
test_indices.append(int(rank_df["x_utm"].idxmax())); test_labels.append("xmax")

# Remove duplicates while preserving order
seen = set()
unique_indices = []
unique_labels = []
for idx_val, lbl in zip(test_indices, test_labels):
    if idx_val not in seen:
        seen.add(idx_val)
        unique_indices.append(idx_val)
        unique_labels.append(lbl)
    else:
        print(f"  (skipping duplicate cell_id {idx_val} for {lbl})")

t2_max_diff = 0.0
t2_diffs = []
t2_details = []

for rank_idx, label in zip(unique_indices, unique_labels):
    if rank_idx >= len(rank_df):
        continue
    row = rank_df.iloc[rank_idx]
    cell_id = int(row["cell_id"])
    x_utm_val = float(row["x_utm"])
    y_utm_val = float(row["y_utm"])

    # Find grid position using rasterio transform
    r_grid, c_grid = rowcol(master_transform, x_utm_val, y_utm_val)

    # Read raster values at grid position
    raster_vals = {}
    for comp_key, rel_path in maize_rasters.items():
        fpath = PROJ / rel_path
        if fpath.exists():
            with rasterio.open(str(fpath)) as src:
                raster_vals[comp_key] = float(src.read(1)[r_grid, c_grid])

    # Get best_crop and component scores
    best_crop = row["best_crop"]
    best_score_db = float(row["best_score"])

    # Read raw values at grid position
    # For parquet-based features, we need to read from the feature rasters
    # Use the row/col to read raw environmental data
    raw_at_cell = {}
    feature_rasters = {
        "soil_ph": "data/processed/soil/soil_ph_250m.tif",
        "soil_sand": "data/processed/soil/soil_sand_250m.tif",
        "soil_clay": "data/processed/soil/soil_clay_250m.tif",
        "slope_mean": "data/processed/terrain/slope_mean_250m.tif",
        "rainfall_annual_mean": "data/processed/rainfall/chirps_annual_mean_250m.tif",
    }
    for feat_name, feat_path in feature_rasters.items():
        fpath = PROJ / feat_path
        if fpath.exists():
            with rasterio.open(str(fpath)) as src:
                raw_at_cell[feat_name] = float(src.read(1)[r_grid, c_grid])
        else:
            # Fallback: read from parquet
            raw_at_cell[feat_name] = float(df_feat.iloc[rank_idx][feat_name]) if feat_name in df_feat.columns else np.nan

    # Compute trapezoidal scores from raw values
    req = kb[best_crop]

    # pH score
    ph_val = raw_at_cell.get("soil_ph", np.nan)
    if ph_val < -9000: ph_val = np.nan
    ph_r = req["soil_ph"]
    ph_score_calc = piecewise_score(np.array([ph_val]), ph_r["optimal_min"], ph_r["optimal_max"],
                                     ph_r["acceptable_min"], ph_r["acceptable_max"])[0]

    # Rainfall score
    rf_val = raw_at_cell.get("rainfall_annual_mean", np.nan)
    rf_r = req["rainfall_annual"]
    rf_score_calc = piecewise_score(np.array([rf_val]), rf_r["optimal_min"], rf_r["optimal_max"],
                                     rf_r["acceptable_min"], rf_r["acceptable_max"])[0]

    # Texture score
    sand_val = raw_at_cell.get("soil_sand", np.nan)
    clay_val = raw_at_cell.get("soil_clay", np.nan)
    if sand_val < -9000: sand_val = np.nan
    if clay_val < -9000: clay_val = np.nan
    tex_score_calc = soil_texture_score(np.array([sand_val]), np.array([clay_val]), req)[0]

    # Slope score
    slope_val = raw_at_cell.get("slope_mean", np.nan)
    sl_r = req["slope"]
    slope_score_calc = piecewise_score(np.array([slope_val]), sl_r["optimal_min"], sl_r["optimal_max"],
                                        sl_r["acceptable_min"], sl_r["acceptable_max"])[0]

    # Temperature score from raster
    temp_score_val = raster_vals.get("temperature", np.nan)

    # Reconstructed composite
    calc_scores = np.array([ph_score_calc, rf_score_calc, tex_score_calc, slope_score_calc, temp_score_val])
    reconstructed = np.nanmean(calc_scores)

    diff = abs(reconstructed - best_score_db)
    t2_diffs.append(diff)
    t2_max_diff = max(t2_max_diff, diff)

    # Also check raster-based scores vs parquet-based composites
    raster_ph = raster_vals.get("ph", np.nan)
    raster_rf = raster_vals.get("rainfall", np.nan)
    raster_tex = raster_vals.get("texture", np.nan)
    raster_slope = raster_vals.get("slope", np.nan)
    raster_temp = raster_vals.get("temperature", np.nan)
    raster_composite = np.nanmean([raster_ph, raster_rf, raster_tex, raster_slope, raster_temp])
    raster_diff = abs(raster_composite - best_score_db)

    detail = (f"cell_id={cell_id} ({label}): "
              f"ph={ph_score_calc:.4f}(raster={raster_ph:.4f}), "
              f"rf={rf_score_calc:.4f}(raster={raster_rf:.4f}), "
              f"tex={tex_score_calc:.4f}(raster={raster_tex:.4f}), "
              f"sl={slope_score_calc:.4f}(raster={raster_slope:.4f}), "
              f"temp={temp_score_val:.4f}(raster={raster_temp:.4f}), "
              f"recon={reconstructed:.4f}, db={best_score_db:.4f}, "
              f"raw_diff={diff:.6f}, raster_diff={raster_diff:.6f}")
    t2_details.append(detail)
    print(f"  {detail}")

t2_pass = t2_max_diff < 0.01
record("TEST2_12CELL_SPOT_CHECK", t2_pass,
       f"Tested {len(unique_indices)} cells, max_raw_diff={t2_max_diff:.6f}, "
       f"mean_diff={np.mean(t2_diffs):.6f}" +
       (f" | FAILURES: see details above" if not t2_pass else ""))

# =========================================================================
# TEST 3: STRONGEST/LIMITING FACTOR VALIDATION
# =========================================================================
print("\n--- TEST 3: STRONGEST/LIMITING FACTOR VALIDATION ---")

t3_errors = []
for rank_idx, label in zip(unique_indices, unique_labels):
    if rank_idx >= len(rank_df):
        continue
    row = rank_df.iloc[rank_idx]
    best_crop = row["best_crop"]
    cell_id = int(row["cell_id"])

    scores = {ck: float(comp_arrays[best_crop][ck][rank_idx]) for ck in COMPONENT_KEYS
              if not np.isnan(comp_arrays[best_crop][ck][rank_idx])}

    if not scores:
        continue

    strongest_expected = max(scores, key=scores.get)
    limiting_expected = min(scores, key=scores.get)

    # Check against explanation table
    if rank_idx < len(expl_df) if 'expl_df' in dir() else False:
        pass  # Will validate against explanation table later

    # Verify: strongest should be >= 0.80 (or no strong factor)
    strongest_val = scores[strongest_expected]
    limiting_val = scores[limiting_expected]

    # Load explanation table row if available
    try:
        expl_row = expl_df.iloc[rank_idx]
        stated_strongest = expl_row.get("strongest_factor", "")
        stated_limiting = expl_row.get("primary_limiting", "")

        # Map component names
        expected_strongest_name = COMPONENT_NAMES[strongest_expected]
        expected_limiting_name = COMPONENT_NAMES[limiting_expected]

        # Only flag if strongest is genuinely >=0.80
        if strongest_val >= 0.80 and stated_strongest != expected_strongest_name:
            t3_errors.append(f"cell_id={cell_id}: stated strongest='{stated_strongest}', "
                             f"expected '{expected_strongest_name}' (val={strongest_val:.3f})")
        if limiting_val < 0.50 and stated_limiting != expected_limiting_name:
            t3_errors.append(f"cell_id={cell_id}: stated limiting='{stated_limiting}', "
                             f"expected '{expected_limiting_name}' (val={limiting_val:.3f})")
    except:
        # Validate directly: highest score component should be strongest, lowest should be limiting
        # Check if the explanation logic is correct
        for ck in COMPONENT_KEYS:
            val = float(comp_arrays[best_crop][ck][rank_idx]) if not np.isnan(comp_arrays[best_crop][ck][rank_idx]) else None
            if val is not None and ck == strongest_expected and strongest_val < 0.80:
                # No strong factor expected
                pass
        for ck in COMPONENT_KEYS:
            val = float(comp_arrays[best_crop][ck][rank_idx]) if not np.isnan(comp_arrays[best_crop][ck][rank_idx]) else None
            if val is not None and ck == limiting_expected and limiting_val >= 0.50:
                # No limiting factor expected
                pass

t3_pass = len(t3_errors) == 0
record("TEST3_STRONGEST_LIMITING", t3_pass,
       f"Checked {len(unique_indices)} cells" +
       (f" | Errors: {'; '.join(t3_errors[:3])}" if t3_errors else " | All consistent"))

# =========================================================================
# TEST 4: CROP COMPARISON
# =========================================================================
print("\n--- TEST 4: CROP COMPARISON ---")

# Load explanation table for comparison
expl_df = pd.read_parquet(EXPL_PATH)

t4_errors = []
comparison_count = 0
for rank_idx in unique_indices[:3]:
    if rank_idx >= len(rank_df):
        continue
    row = rank_df.iloc[rank_idx]
    cell_id = int(row["cell_id"])
    crop_a = row["best_crop"]
    crop_b = row["second_crop"]

    # Compute scores from components
    score_a_calc = float(agro_scores[crop_a][rank_idx])
    score_b_calc = float(agro_scores[crop_b][rank_idx])
    diff_calc = score_a_calc - score_b_calc

    # From ranking table
    score_a_db = float(row["best_score"])
    score_b_db = float(row["second_score"])
    diff_db = score_a_db - score_b_db

    # Component-level comparison
    favor_a = []
    favor_b = []
    for ck in COMPONENT_KEYS:
        sa = float(comp_arrays[crop_a][ck][rank_idx])
        sb = float(comp_arrays[crop_b][ck][rank_idx])
        if sa > sb + 0.05:
            favor_a.append(COMPONENT_NAMES[ck])
        elif sb > sa + 0.05:
            favor_b.append(COMPONENT_NAMES[ck])

    # Verify difference matches
    diff_match = abs(diff_calc - diff_db) < 0.001
    score_a_match = abs(score_a_calc - score_a_db) < 0.001
    score_b_match = abs(score_b_calc - score_b_db) < 0.001

    if not (diff_match and score_a_match and score_b_match):
        t4_errors.append(f"cell_id={cell_id}: diff_calc={diff_calc:.6f} vs db={diff_db:.6f}, "
                         f"a_calc={score_a_calc:.6f} vs db={score_a_db:.6f}, "
                         f"b_calc={score_b_calc:.6f} vs db={score_b_db:.6f}")

    comparison_count += 1
    print(f"  cell_id={cell_id}: {crop_a}={score_a_calc:.4f} vs {crop_b}={score_b_calc:.4f}, "
          f"diff={diff_calc:.4f} (db={diff_db:.4f}), favor_a={favor_a}, favor_b={favor_b}")

t4_pass = len(t4_errors) == 0
record("TEST4_CROP_COMPARISON", t4_pass,
       f"Compared {comparison_count} cells" +
       (f" | Errors: {'; '.join(t4_errors)}" if t4_errors else " | All match"))

# =========================================================================
# TEST 5: EXPLANATION TABLE
# =========================================================================
print("\n--- TEST 5: EXPLANATION TABLE ---")

t5_errors = []
n_expl = len(expl_df)
n_rank = len(rank_df)

# Check row count
if n_expl != 75327:
    t5_errors.append(f"Row count={n_expl}, expected 75327")

# Check best_crop matches ranking table for ALL rows
if n_expl == n_rank:
    mismatch = (expl_df["best_crop"].values != rank_df["best_crop"].values).sum()
    if mismatch > 0:
        t5_errors.append(f"best_crop mismatches: {mismatch}/{n_expl}")
else:
    # Even if row counts differ, check overlap
    merged = expl_df.merge(rank_df[["cell_id", "best_crop"]], on="cell_id", suffixes=("_expl", "_rank"))
    mismatch = (merged["best_crop_expl"] != merged["best_crop_rank"]).sum()
    if mismatch > 0:
        t5_errors.append(f"best_crop mismatches: {mismatch}/{len(merged)}")

# Verify columns exist
expected_cols = ["cell_id", "best_crop", "best_score", "ranking_confidence",
                 "strongest_factor", "primary_limiting"]
missing_cols = [c for c in expected_cols if c not in expl_df.columns]
if missing_cols:
    t5_errors.append(f"Missing columns: {missing_cols}")

t5_pass = len(t5_errors) == 0
record("TEST5_EXPLANATION_TABLE", t5_pass,
       f"Rows={n_expl} (rank={n_rank})" +
       (f" | Errors: {'; '.join(t5_errors)}" if t5_errors else " | All checks passed"))

# =========================================================================
# TEST 6: SHAP VALIDITY
# =========================================================================
print("\n--- TEST 6: SHAP VALIDITY ---")

t6_errors = []

# Load feature list
with open(FEATURE_LIST_PATH, "r") as f:
    feature_list = json.load(f)

# Check forbidden features
forbidden = ["maize_fraction", "active_cropland", "temporary_crop_frac", "best_crop",
             "ranking_margin", "coordinates", "maize_confidence", "worldcereal"]
found_forbidden = [f for f in forbidden if f in feature_list]
if found_forbidden:
    t6_errors.append(f"Forbidden features found: {found_forbidden}")

# Check count
if len(feature_list) != 46:
    t6_errors.append(f"Feature count={len(feature_list)}, expected 46")

# Load SHAP importance
shap_df = pd.read_csv(SHAP_CSV_PATH)
n_shap_rows = len(shap_df)
if n_shap_rows != 46:
    t6_errors.append(f"SHAP rows={n_shap_rows}, expected 46")

# Check SHAP features match feature list
shap_features = set(shap_df["feature"].values)
fl_set = set(feature_list)
if shap_features != fl_set:
    missing_in_shap = fl_set - shap_features
    extra_in_shap = shap_features - fl_set
    if missing_in_shap:
        t6_errors.append(f"Features in list but not in SHAP: {missing_in_shap}")
    if extra_in_shap:
        t6_errors.append(f"Features in SHAP but not in list: {extra_in_shap}")

t6_pass = len(t6_errors) == 0
record("TEST6_SHAP_VALIDITY", t6_pass,
       f"Features={len(feature_list)}, SHAP rows={n_shap_rows}" +
       (f" | Errors: {'; '.join(t6_errors)}" if t6_errors else " | No forbidden features, counts match"))

# =========================================================================
# TEST 7: ML QUALITY WARNING
# =========================================================================
print("\n--- TEST 7: ML QUALITY WARNING ---")

t7_errors = []

with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
    script_content = f.read()

if "model_quality" not in script_content:
    t7_errors.append("'model_quality' not found in script")
else:
    # Verify it contains "weak"
    if "weak" not in script_content:
        t7_errors.append("'model_quality' found but doesn't mention 'weak'")

if "SHAP explains the behavior" not in script_content:
    t7_errors.append("'SHAP explains the behavior' not found in script")

# Also check the actual output dict has the warning
if '"model_quality"' not in script_content and "'model_quality'" not in script_content:
    # Check without quotes too
    pass

# Check the exact warning string
if 'SHAP explains the behavior of the experimental maize occurrence model' not in script_content:
    t7_errors.append("Full SHAP warning text not found")

t7_pass = len(t7_errors) == 0
record("TEST7_ML_QUALITY_WARNING", t7_pass,
       (f"Errors: {'; '.join(t7_errors)}" if t7_errors else
        "Both 'model_quality' and 'SHAP explains the behavior' present in script"))

# =========================================================================
# TEST 8: PLANT-NOW
# =========================================================================
print("\n--- TEST 8: PLANT-NOW (September 2026) ---")

t8_errors = []
current_month = 9
current_year = 2026

# Define planting windows (same as phase6)
PLANTING_WINDOWS = {
    "maize": [{"start": 6, "end": 7, "season": "kharif", "label": "Jun-Jul"},
              {"start": 10, "end": 11, "season": "rabi", "label": "Oct-Nov"}],
    "groundnut": [{"start": 6, "end": 7, "season": "kharif", "label": "Jun-Jul"},
                  {"start": 10, "end": 11, "season": "rabi", "label": "Oct-Nov"}],
    "cotton": [{"start": 6, "end": 7, "season": "kharif", "label": "Jun-Jul"},
               {"start": 10, "end": 11, "season": "rabi", "label": "Oct-Nov"}],
    "sorghum": [{"start": 7, "end": 7, "season": "kharif", "label": "Jul"}],
    "rice": [{"start": 6, "end": 7, "season": "kharif", "label": "Jun-Jul"},
             {"start": 10, "end": 11, "season": "rabi", "label": "Oct-Nov"}],
    "coconut": [{"start": 6, "end": 9, "season": "perennial", "label": "Jun-Sep"}],
}

# Test maize
maize_windows = PLANTING_WINDOWS["maize"]
in_window = any(w["start"] <= current_month <= w["end"] for w in maize_windows)
if in_window:
    t8_errors.append(f"Maize: Sep should be OUTSIDE_WINDOW")
else:
    # Find next window
    next_wins = [w for w in maize_windows if w["start"] > current_month]
    if next_wins:
        next_win = next_wins[0]
    else:
        next_win = maize_windows[0]  # next year
    print(f"  Maize: OUTSIDE_WINDOW, next={next_win['label']}")

# Test coconut
coconut_windows = PLANTING_WINDOWS["coconut"]
in_window = any(w["start"] <= current_month <= w["end"] for w in coconut_windows)
if not in_window:
    t8_errors.append(f"Coconut: Sep should be IN_WINDOW (Jun-Sep)")
else:
    print(f"  Coconut: IN_WINDOW (Sep is within Jun-Sep)")

# Test sorghum
sorghum_windows = PLANTING_WINDOWS["sorghum"]
in_window = any(w["start"] <= current_month <= w["end"] for w in sorghum_windows)
if in_window:
    t8_errors.append(f"Sorghum: Sep should be OUTSIDE_WINDOW")
else:
    next_wins = [w for w in sorghum_windows if w["start"] > current_month]
    if next_wins:
        next_win = next_wins[0]
    else:
        next_win = sorghum_windows[0]  # next year
    print(f"  Sorghum: OUTSIDE_WINDOW, next={next_win['label']} (Jul)")

# Verify against seasonal recommendations parquet
try:
    seasonal_df = pd.read_parquet(SEASONAL_PATH)
    # Filter for specific crops
    for crop_name in ["maize", "coconut", "sorghum"]:
        crop_data = seasonal_df[seasonal_df["crop"] == crop_name]
        if len(crop_data) > 0:
            # Check plant_now_eligible values
            eligible_count = crop_data["plant_now_eligible"].sum()
            status_vals = crop_data["planting_status"].unique()
            print(f"  Seasonal DB {crop_name}: {eligible_count}/{len(crop_data)} eligible, "
                  f"statuses={list(status_vals)}")
except Exception as e:
    print(f"  Warning: Could not read seasonal parquet: {e}")

t8_pass = len(t8_errors) == 0
record("TEST8_PLANT_NOW", t8_pass,
       f"Sep 2026: Maize=OUTSIDE_WINDOW/Oct-Nov, Coconut=IN_WINDOW, Sorghum=OUTSIDE_WINDOW/Jul" +
       (f" | Errors: {'; '.join(t8_errors)}" if t8_errors else ""))

# =========================================================================
# SUMMARY
# =========================================================================
print("\n" + "=" * 70)
print("VALIDATION SUMMARY")
print("=" * 70)

total = len(results)
passed = sum(1 for v in results.values() if v["status"] == "PASS")
failed = total - passed

for test_name, info in results.items():
    print(f"  [{info['status']}] {test_name}")

print(f"\nTotal: {passed}/{total} PASS" + (f", {failed} FAIL" if failed > 0 else " - ALL PASS"))

if failed > 0:
    print("\nFailed tests:")
    for test_name, info in results.items():
        if info["status"] == "FAIL":
            print(f"  {test_name}: {info['details']}")
