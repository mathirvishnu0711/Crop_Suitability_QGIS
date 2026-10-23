"""
Phase 4A+: Temperature-Enhanced Agronomic Suitability Engine
=============================================================
Extends Phase 4A by adding temperature as a 5th scored component.
Backs up original Phase 4A rasters. Produces updated outputs.
"""
import json, os, sys, warnings, shutil
import numpy as np
import pandas as pd
import rasterio

warnings.filterwarnings("ignore", category=DeprecationWarning)
sys.stdout.reconfigure(encoding="utf-8")

PROJ = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
GRID_PATH = f"{PROJ}/data/processed/grid/analysis_grid_template_250m.tif"
MASK_PATH = f"{PROJ}/data/processed/masks/district_mask_250m.tif"
FEAT_PATH = f"{PROJ}/data/processed/features/spatial_features_250m.parquet"
KB_PATH   = f"{PROJ}/data/knowledge/crop_requirements.json"
OUT_DIR   = f"{PROJ}/data/processed/suitability"
TEMP_DIR  = f"{PROJ}/data/processed/climate/temperature"
WC_PATH   = f"{PROJ}/data/processed/labels/maize/maize_fraction_250m.tif"
BACKUP_DIR = f"{PROJ}/data/processed/suitability/phase4a_backup"

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)

# ================================================================
# 1. BACKUP OLD PHASE 4A RASTERS
# ================================================================
print("Backing up Phase 4A rasters ...")
backup_files = [
    "maize_agronomic_suitability_250m.tif",
    "groundnut_agronomic_suitability_250m.tif",
    "cotton_agronomic_suitability_250m.tif",
    "sorghum_agronomic_suitability_250m.tif",
    "rice_agronomic_suitability_250m.tif",
    "coconut_agronomic_suitability_250m.tif",
    "best_crop_agronomic_250m.tif",
    "crop_suitability_rankings_250m.parquet",
]
for fn in backup_files:
    src_path = os.path.join(OUT_DIR, fn)
    dst_path = os.path.join(BACKUP_DIR, fn)
    if os.path.exists(src_path) and not os.path.exists(dst_path):
        shutil.copy2(src_path, dst_path)
        print(f"  Backed up: {fn}")

# ================================================================
# 2. LOAD DATA
# ================================================================
print("\nLoading Phase 2 grid and features ...")
with rasterio.open(GRID_PATH) as src:
    profile = src.profile.copy()
    transform = src.transform
    crs = src.crs
    H, W = src.height, src.width

df = pd.read_parquet(FEAT_PATH)
cell_ids = df["cell_id"].values
N = len(df)
print(f"  Grid: {W}x{H} = {H*W} total cells, district cells: {N}")

with open(KB_PATH, "r", encoding="utf-8") as f:
    kb_raw = json.load(f)

kb = {}
for r in kb_raw:
    for k in ["optimal_min", "optimal_max", "acceptable_min", "acceptable_max"]:
        if k in r and r[k] is not None:
            r[k] = float(r[k])
    kb.setdefault(r["crop"], {})[r["parameter"]] = r

# ================================================================
# 3. PIECEWISE TRAPEZOIDAL SUITABILITY FUNCTION
# ================================================================
def piecewise_score(value, om, ox, am, ax):
    v = np.asarray(value, dtype=float)
    s = np.full_like(v, np.nan)
    inside_opt = (v >= om) & (v <= ox)
    s[inside_opt] = 1.0
    mask_below = (~inside_opt) & (v >= am) & (v < om)
    if om > am:
        s[mask_below] = (v[mask_below] - am) / (om - am)
    else:
        s[mask_below] = 0.0
    mask_above = (~inside_opt) & (v > ox) & (v <= ax)
    if ax > ox:
        s[mask_above] = (ax - v[mask_above]) / (ax - ox)
    else:
        s[mask_above] = 0.0
    s[(v < am) | (v > ax)] = 0.0
    s[np.isnan(v)] = np.nan
    return np.clip(s, 0.0, 1.0)

# ================================================================
# 4. SOIL TEXTURE CLASSIFICATION
# ================================================================
def classify_texture_usda(sand, silt, clay):
    n = len(sand)
    total = sand + silt + clay
    cls = np.full(n, -1, dtype=int)
    valid = total > 0
    s  = sand[valid]  / total[valid] * 100
    si = silt[valid]  / total[valid] * 100
    c  = clay[valid]  / total[valid] * 100
    out = np.full(int(valid.sum()), -1, dtype=int)
    out[(c < 12) & (s >= 85)] = 1
    out[(c < 12) & (s >= 70) & (s < 85)] = 2
    out[(c < 20) & (s >= 50) & (s < 70)] = 3
    out[(c < 20) & (s < 50) & (si < 50) & (s >= 23)] = 4
    out[(c < 20) & (si >= 50) & (s < 50)] = 5
    out[(c < 12) & (si >= 80)] = 6
    out[(c >= 20) & (c < 35) & (s >= 45) & (s < 80)] = 7
    out[(c >= 20) & (c < 35) & (s < 45) & (si < 20)] = 8
    out[(c >= 20) & (c < 40) & (si >= 20) & (s < 20)] = 9
    out[(c >= 35) & (s >= 45)] = 10
    out[(c >= 40) & (si >= 40) & (s < 20)] = 11
    out[(c >= 40) & (s < 20) & (si < 40)] = 12
    out[out == -1] = 4
    cls[valid] = out
    return cls

# ================================================================
# 5. EXTRACT GRIDDED VALUES
# ================================================================
print("\nExtracting gridded environmental values ...")
ph_raw     = df["soil_ph"].values.astype(float);       ph_raw[ph_raw < 0] = np.nan
sand_raw   = df["soil_sand"].values.astype(float);     sand_raw[sand_raw < 0] = np.nan
clay_raw   = df["soil_clay"].values.astype(float);     clay_raw[clay_raw < 0] = np.nan
silt_raw   = df["soil_silt"].values.astype(float);     silt_raw[silt_raw < 0] = np.nan
slope_raw  = df["slope_mean"].values.astype(float)
elev_raw   = df["elevation_mean"].values.astype(float)
rain_annual = df["rainfall_annual_mean"].values.astype(float)

texture_class = classify_texture_usda(
    np.nan_to_num(sand_raw, nan=0),
    np.nan_to_num(silt_raw, nan=0),
    np.nan_to_num(clay_raw, nan=0),
)

# ================================================================
# 6. LOAD TEMPERATURE SCORES
# ================================================================
print("\nLoading temperature suitability scores ...")
temp_score = {}
crops = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]

with rasterio.open(MASK_PATH) as src:
    mask_data = src.read(1)
    district_cells = mask_data.ravel()

for crop in crops:
    temp_file = os.path.join(OUT_DIR, f"temperature_score_{crop}_250m.tif")
    with rasterio.open(temp_file) as src:
        full_temp = src.read(1).ravel()
        temp_score[crop] = full_temp[cell_ids]
    valid = ~np.isnan(temp_score[crop])
    print(f"  {crop}: mean={np.nanmean(temp_score[crop]):.3f} "
          f"range=[{np.nanmin(temp_score[crop]):.3f}, {np.nanmax(temp_score[crop]):.3f}] "
          f"({valid.sum()} valid cells)")

# ================================================================
# 7. CROP SUITABILITY COMPONENTS (5 components)
# ================================================================
def soil_texture_score(sand, clay, req):
    s_r = req.get("soil_sand", {})
    c_r = req.get("soil_clay", {})
    s_score = piecewise_score(sand,
              s_r.get("optimal_min", 30), s_r.get("optimal_max", 60),
              s_r.get("acceptable_min", 10), s_r.get("acceptable_max", 80))
    c_score = piecewise_score(clay,
              c_r.get("optimal_min", 15), c_r.get("optimal_max", 35),
              c_r.get("acceptable_min", 5),  c_r.get("acceptable_max", 55))
    return np.nanmean(np.stack([s_score, c_score], axis=0), axis=0)

print("\nComputing per-crop suitability scores (5 components) ...")
COMPONENT_KEYS = ["ph", "rainfall", "texture", "slope", "temperature"]
N_COMP = len(COMPONENT_KEYS)
crop_scores = {}
crop_components = {}

for crop in crops:
    req = kb[crop]
    comp = {}

    # pH
    ph_r = req["soil_ph"]
    comp["ph"] = piecewise_score(ph_raw,
                  ph_r["optimal_min"], ph_r["optimal_max"],
                  ph_r["acceptable_min"], ph_r["acceptable_max"])

    # Rainfall
    rf_r = req["rainfall_annual"]
    comp["rainfall"] = piecewise_score(rain_annual,
                        rf_r["optimal_min"], rf_r["optimal_max"],
                        rf_r["acceptable_min"], rf_r["acceptable_max"])

    # Soil texture (sand + clay)
    comp["texture"] = soil_texture_score(sand_raw, clay_raw, req)

    # Slope
    sl_r = req["slope"]
    comp["slope"] = piecewise_score(slope_raw,
                      sl_r["optimal_min"], sl_r["optimal_max"],
                      sl_r["acceptable_min"], sl_r["acceptable_max"])

    # Temperature (from pre-computed scores)
    comp["temperature"] = temp_score[crop]

    # Composite: equal weights across 5 components
    stacked = np.stack([comp[k] for k in COMPONENT_KEYS], axis=0)
    composite = np.nanmean(stacked, axis=0)

    crop_scores[crop] = composite
    crop_components[crop] = comp

    print(f"  {crop:12s}: mean={np.nanmean(composite):.3f}  "
          f"median={np.nanmedian(composite):.3f}  "
          f"max={np.nanmax(composite):.3f}")

# ================================================================
# 8. WRITE SUITABILITY RASTERS
# ================================================================
print("\nWriting suitability rasters ...")
meta = profile.copy()
meta.update(dtype="float32", count=1, nodata=np.nan, compress="deflate")

for crop in crops:
    out_path = f"{OUT_DIR}/{crop}_agronomic_suitability_250m.tif"
    full_grid = np.full(H * W, np.nan, dtype=np.float32)
    full_grid[cell_ids] = crop_scores[crop].astype(np.float32)
    with rasterio.open(out_path, "w", **meta) as dst:
        dst.write(full_grid.reshape(H, W), 1)
    print(f"  Written: {os.path.basename(out_path)}")

# ================================================================
# 9. MULTI-CROP RANKING TABLE
# ================================================================
print("\nBuilding multi-crop ranking table ...")
rank_df = df[["cell_id", "x_utm", "y_utm"]].copy()

for crop in crops:
    rank_df[f"{crop}_score"] = crop_scores[crop]

score_cols = [f"{c}_score" for c in crops]
score_matrix = rank_df[score_cols].values
crop_arr = np.array(crops)

best_crop_arr  = np.full(N, "", dtype=object)
best_score_arr = np.full(N, np.nan)
sec_crop_arr   = np.full(N, "", dtype=object)
sec_score_arr  = np.full(N, np.nan)
thd_crop_arr   = np.full(N, "", dtype=object)
thd_score_arr  = np.full(N, np.nan)

for i in range(N):
    s = score_matrix[i]
    ok = ~np.isnan(s)
    if not np.any(ok):
        continue
    order = np.argsort(-s[ok])
    vc = crop_arr[ok]
    vs = s[ok]
    best_crop_arr[i]  = vc[order[0]]
    best_score_arr[i] = vs[order[0]]
    if len(order) > 1:
        sec_crop_arr[i]  = vc[order[1]]
        sec_score_arr[i] = vs[order[1]]
    if len(order) > 2:
        thd_crop_arr[i]  = vc[order[2]]
        thd_score_arr[i] = vs[order[2]]

rank_df["best_crop"]   = best_crop_arr
rank_df["best_score"]  = best_score_arr
rank_df["second_crop"] = sec_crop_arr
rank_df["second_score"]= sec_score_arr
rank_df["third_crop"]  = thd_crop_arr
rank_df["third_score"] = thd_score_arr
rank_df["evidence_completeness"] = N_COMP / 6.0  # 5 of 6

# Ranking margin
rank_df["ranking_margin"] = rank_df["best_score"] - rank_df["second_score"]

# Ranking confidence (qualitative)
def classify_confidence(margin):
    if margin < 0.05:
        return "very_low"
    elif margin < 0.10:
        return "low"
    elif margin < 0.20:
        return "moderate"
    else:
        return "high"

rank_df["ranking_confidence"] = rank_df["ranking_margin"].apply(classify_confidence)

rank_path = f"{OUT_DIR}/crop_suitability_rankings_250m.parquet"
rank_df.to_parquet(rank_path, index=False)
print(f"  Written: {os.path.basename(rank_path)} ({len(rank_df)} cells)")

# ================================================================
# 10. BEST-CROP RASTER
# ================================================================
print("\nCreating best-crop raster ...")
legend = {"maize": 1, "groundnut": 2, "cotton": 3,
          "sorghum": 4, "rice": 5, "coconut": 6}

bc_full = np.full(H * W, 0, dtype=np.float32)
for i in range(N):
    cn = best_crop_arr[i]
    if cn and cn in legend:
        bc_full[cell_ids[i]] = float(legend[cn])

meta_bc = profile.copy()
meta_bc.update(dtype="float32", count=1, nodata=0, compress="deflate")
bc_path = f"{OUT_DIR}/best_crop_agronomic_250m.tif"
with rasterio.open(bc_path, "w", **meta_bc) as dst:
    dst.write(bc_full.reshape(H, W), 1)

legend_df = pd.DataFrame([{"code": v, "crop": k} for k, v in legend.items()])
legend_path = f"{OUT_DIR}/best_crop_legend.csv"
legend_df.to_csv(legend_path, index=False)
print(f"  Written: {os.path.basename(bc_path)}")

# Best-crop distribution
print("\nBest-crop distribution:")
for cn, code in legend.items():
    count = np.sum(bc_full[cell_ids] == code)
    print(f"  {cn:12s}: {count:6d} cells ({100*count/N:.1f}%)")

# ================================================================
# 11. COMPONENT RASTERS (maize)
# ================================================================
print("\nWriting component rasters for maize ...")
meta_c = profile.copy()
meta_c.update(dtype="float32", count=1, nodata=np.nan, compress="deflate")
for cname, cdata in crop_components["maize"].items():
    out_path = f"{OUT_DIR}/maize_{cname}_score_250m.tif"
    full = np.full(H * W, np.nan, dtype=np.float32)
    full[cell_ids] = cdata.astype(np.float32)
    with rasterio.open(out_path, "w", **meta_c) as dst:
        dst.write(full.reshape(H, W), 1)
    print(f"  Written: {os.path.basename(out_path)}")

# ================================================================
# 12. CROSS-CHECK: MAIZE AGRONOMIC vs WORLDCEREAL
# ================================================================
print("\nCross-checking maize agronomic vs WorldCereal ...")
with rasterio.open(WC_PATH) as src:
    wc_all = src.read(1).ravel()
wc_frac = wc_all[cell_ids]

maize_agro = crop_scores["maize"]
wc_maize_pos = wc_frac > 0
wc_valid = ~np.isnan(wc_frac)

print(f"  Cells with WC maize > 0: {int(wc_maize_pos.sum())}")
if wc_maize_pos.sum() > 0:
    mean_agro_observed = np.nanmean(maize_agro[wc_maize_pos])
    mean_agro_all = np.nanmean(maize_agro)
    print(f"  Mean agronomic suitability where WC maize observed: {mean_agro_observed:.4f}")
    print(f"  Mean agronomic suitability (all district): {mean_agro_all:.4f}")
    print(f"  Ratio (observed/all): {mean_agro_observed/mean_agro_all:.2f}x")

from scipy.stats import spearmanr
mask_sc = ~(np.isnan(maize_agro) | np.isnan(wc_frac))
if mask_sc.sum() > 10:
    rho, pval = spearmanr(maize_agro[mask_sc], wc_frac[mask_sc])
    print(f"  Spearman rank correlation: rho={rho:.4f}, p={pval:.4e}")
else:
    rho, pval = np.nan, np.nan
    print("  Spearman: insufficient data")

# ================================================================
# 13. COMPARE OLD vs NEW RANKINGS
# ================================================================
print("\nComparing old vs new rankings ...")
old_rank_path = os.path.join(BACKUP_DIR, "crop_suitability_rankings_250m.parquet")
if os.path.exists(old_rank_path):
    old_df = pd.read_parquet(old_rank_path)
    old_best = old_df["best_crop"].values
    new_best = rank_df["best_crop"].values
    
    changed = (old_best != new_best) & ~(old_best == "") & ~(new_best == "")
    n_changed = changed.sum()
    print(f"  Cells where best crop changed: {n_changed} ({100*n_changed/N:.1f}%)")
    
    if n_changed > 0:
        print("\n  Transition matrix:")
        for old_c in crops:
            for new_c in crops:
                count = ((old_best == old_c) & (new_best == new_c)).sum()
                if count > 0 and old_c != new_c:
                    print(f"    {old_c:12s} -> {new_c:12s}: {count:5d} cells")
    
    # Margin comparison
    old_margin = old_df["ranking_margin"].values
    new_margin = rank_df["ranking_margin"].values
    valid_mask = ~(np.isnan(old_margin) | np.isnan(new_margin))
    print(f"\n  Margin change: mean old={np.nanmean(old_margin):.4f} -> new={np.nanmean(new_margin):.4f}")
    print(f"  Margin difference: mean={np.nanmean(new_margin[valid_mask] - old_margin[valid_mask]):.4f}")
else:
    print("  No old rankings found for comparison")

# ================================================================
# SUMMARY
# ================================================================
print("\n" + "=" * 70)
print("PHASE 4A+ SUITABILITY ENGINE COMPLETE")
print("=" * 70)
print(f"Crops: {crops}")
print(f"Components: {COMPONENT_KEYS}")
print(f"Temperature: INCLUDED (WorldClim 2.1, 2.5 arc-min)")
print(f"Weighting: Equal (1/{N_COMP} each)")
print(f"Grid: {W}x{H}, EPSG:{crs.to_epsg()}")
print(f"District cells: {N}")
print(f"Evidence completeness: {N_COMP}/6 = {100*N_COMP/6:.1f}%")
print(f"Suitability rasters: 6")
print(f"Output directory: {OUT_DIR}")
print(f"Backup directory: {BACKUP_DIR}")
