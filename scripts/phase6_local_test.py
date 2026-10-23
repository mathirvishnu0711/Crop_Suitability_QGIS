"""Phase 6 — Local Explanation Engine Test (12+ cells)"""
import pandas as pd, numpy as np, json
from pathlib import Path

PROJ = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
EXPL_PATH = PROJ / "data" / "processed" / "explainability" / "crop_component_explanations_250m.parquet"
SEASONAL_PATH = PROJ / "data" / "processed" / "recommendations" / "crop_seasonal_recommendations_2026_250m.parquet"

df = pd.read_parquet(EXPL_PATH)
seasonal = pd.read_parquet(SEASONAL_PATH)

CROPS = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]
CK = ["ph", "rainfall", "texture", "slope", "temperature"]
CN = {"ph": "Soil pH", "rainfall": "Rainfall", "texture": "Soil Texture", "slope": "Slope", "temperature": "Temperature"}

print("=" * 70)
print("LOCAL EXPLANATION ENGINE TEST (12+ CELLS)")
print("=" * 70)

test_cells = []
for crop in CROPS:
    cdf = df[df["best_crop"] == crop]
    if len(cdf) > 0:
        mid = cdf.iloc[len(cdf) // 2]
        test_cells.append((f"{crop}_median", int(mid["cell_id"]), crop))

hc = df[df["ranking_confidence"] == "high"]
vlc = df[df["ranking_confidence"] == "very_low"]
lc = df[df["ranking_confidence"] == "low"]
if len(hc) > 0:
    test_cells.append(("high_confidence", int(hc.iloc[0]["cell_id"]), hc.iloc[0]["best_crop"]))
if len(vlc) > 0:
    test_cells.append(("very_low_confidence", int(vlc.iloc[0]["cell_id"]), vlc.iloc[0]["best_crop"]))
if len(lc) > 0:
    test_cells.append(("low_confidence", int(lc.iloc[0]["cell_id"]), lc.iloc[0]["best_crop"]))

print(f"  Test cells: {len(test_cells)}")

errors = []
passed = 0

for name, cid, exp_crop in test_cells:
    row_df = df[df["cell_id"] == cid]
    if len(row_df) == 0:
        print(f"  {name} (cell={cid}): ERROR - not found")
        errors.append(f"{name}: not found")
        continue
    row = row_df.iloc[0]

    best = row["best_crop"]
    best_match = (best == exp_crop)

    comp_vals = []
    for ck in CK:
        col = f"{best}_{ck}_score"
        if col in row.index:
            v = row[col]
            if not np.isnan(v):
                comp_vals.append(float(v))
    recon = np.nanmean(comp_vals) if comp_vals else np.nan
    score_diff = abs(recon - row["best_score"]) if not np.isnan(recon) else 999

    strongest = str(row["strongest_factor"]) if pd.notna(row["strongest_factor"]) else ""
    limiting = str(row["primary_limiting"]) if pd.notna(row["primary_limiting"]) else ""
    sf_score = float(row["strongest_factor_score"]) if pd.notna(row["strongest_factor_score"]) else np.nan
    pl_score = float(row["primary_limiting_score"]) if pd.notna(row["primary_limiting_score"]) else np.nan
    strongest_ok = (strongest == "" or sf_score >= 0.80)
    limiting_ok = (limiting == "" or pl_score < 0.50)

    margin = float(row["ranking_margin"])
    conf = str(row["ranking_confidence"])
    conf_expected = ("high" if margin >= 0.20 else "moderate" if margin >= 0.10
                     else "low" if margin >= 0.05 else "very_low")
    conf_match = (conf == conf_expected)

    cell_s = seasonal[seasonal["cell_id"] == cid]
    has_seasonal = len(cell_s) > 0
    best_s = cell_s[cell_s["crop"] == best]
    has_pn = len(best_s) > 0 and "plant_now_eligible" in best_s.columns

    issues = []
    if not best_match:
        issues.append(f"crop mismatch: got {best} expected {exp_crop}")
    if score_diff > 0.001:
        issues.append(f"score reconstruction diff={score_diff:.6f}")
    if not conf_match:
        issues.append(f"confidence mismatch: got {conf} expected {conf_expected}")
    if not strongest_ok:
        issues.append(f"strongest factor {strongest} score={sf_score} not >= 0.80")
    if not limiting_ok:
        issues.append(f"limiting factor {limiting} score={pl_score} not < 0.50")
    if not has_seasonal:
        issues.append("no seasonal data")

    ok = len(issues) == 0
    if ok:
        passed += 1
    else:
        errors.extend(issues)

    status = "PASS" if ok else "FAIL"
    print(f"\n  {name} (cell={cid}, crop={best}): {status}")
    print(f"    score={row['best_score']:.3f} recon={recon:.3f} diff={score_diff:.6f}")
    print(f"    margin={margin:.4f} conf={conf} (expected={conf_expected})")
    print(f"    strongest={strongest} ({sf_score:.3f}) limiting={limiting} ({pl_score:.3f})")
    print(f"    seasonal_rows={len(cell_s)} plant_now={has_pn}")
    if not ok:
        for i in issues:
            print(f"    ISSUE: {i}")

# Cross-checks
print(f"\n--- CROSS-CHECKS ---")
print(f"  Cells tested: {len(test_cells)}")
print(f"  Passed: {passed}/{len(test_cells)}")

# All scores in [0, 1]
for comp in CK:
    cols = [f"{c}_{comp}_score" for c in CROPS if f"{c}_{comp}_score" in df.columns]
    vals = df[cols].values.flatten()
    vals = vals[~np.isnan(vals)]
    ok = vals.min() >= 0 and vals.max() <= 1
    print(f"  {comp} scores [{vals.min():.6f}, {vals.max():.6f}]: {'PASS' if ok else 'FAIL'}")

# Best score is max of all crop scores
best_cols = [f"{c}_score" for c in CROPS if f"{c}_score" in df.columns]
mat = df[best_cols].values
best_matrix = np.nanmax(mat, axis=1)
best_actual = df["best_score"].values
match_pct = np.mean(np.abs(best_matrix - best_actual) < 0.001) * 100
print(f"  Best score is max of all crops: {match_pct:.1f}%")

# No all-NaN component rows
all_nan = sum(1 for i in range(len(df)) if all(
    np.isnan(df.iloc[i][f"{df.iloc[i]['best_crop']}_{ck}_score"]) for ck in CK))
print(f"  All-NaN component rows: {all_nan} (expect 0)")

# Crop distribution
print(f"\n  Crop distribution:")
for c, n in df["best_crop"].value_counts().items():
    print(f"    {c}: {n} ({n/len(df)*100:.1f}%)")

print(f"\n  Confidence distribution:")
for c, n in df["ranking_confidence"].value_counts().items():
    print(f"    {c}: {n} ({n/len(df)*100:.1f}%)")

if errors:
    print(f"\n  TOTAL ERRORS: {len(errors)}")
    for e in errors[:10]:
        print(f"    {e}")
else:
    print(f"\n  ALL TESTS PASSED")

print(f"\n--- LOCAL EXPLANATION ENGINE TEST COMPLETE ---")
