"""Phase 6 — Seasonal Explanation Validation"""
import pandas as pd, numpy as np
from pathlib import Path

PROJ = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
SEASONAL_PATH = PROJ / "data" / "processed" / "recommendations" / "crop_seasonal_recommendations_2026_250m.parquet"

seasonal = pd.read_parquet(SEASONAL_PATH)
print("=" * 70)
print("SEASONAL EXPLANATION VALIDATION (Sep 2026 snapshot)")
print("=" * 70)

# 1. Window status for each crop
print("\n--- 1. SEPTEMBER 2026 WINDOW STATUS ---")
for crop in sorted(seasonal["crop"].unique()):
    cd = seasonal[seasonal["crop"] == crop]
    iw = cd["plant_now_eligible"].sum()
    status = cd["planting_status"].iloc[0]
    print(f"  {crop}: IN_WINDOW={iw}/{len(cd)}, status={status}")

# 2. Only coconut IN_WINDOW
print("\n--- 2. ONLY COCONUT IN_WINDOW ---")
crops_in = seasonal[seasonal["plant_now_eligible"] == True]["crop"].unique()
print(f"  Crops IN_WINDOW: {list(crops_in)}")
ok = set(crops_in) == {"coconut"}
print(f"  {'PASS' if ok else 'FAIL'}: Only coconut IN_WINDOW in September 2026")

# 3. Seasonal score equation check (where scores exist)
print("\n--- 3. SEASONAL SCORE EQUATION CHECK ---")
scored = seasonal[seasonal["seasonal_score"].notna()].copy()
if len(scored) > 0:
    # Check if agro_score exists or if we need to derive it
    has_agro = "agro_score" in scored.columns
    print(f"  Rows with seasonal_score: {len(scored)}")
    print(f"  Has agro_score column: {has_agro}")
    if has_agro:
        mismatches = 0
        sample = scored.head(100)
        for _, row in sample.iterrows():
            agro = row["agro_score"] if not np.isnan(row["agro_score"]) else 0
            rf = row["rainfall_score"] if not np.isnan(row["rainfall_score"]) else 0
            temp = row["temperature_score"] if not np.isnan(row["temperature_score"]) else 0
            cal = 1.0 if row["plant_now_eligible"] else 0.3
            expected = 0.3 * agro + 0.3 * rf + 0.2 * temp + 0.2 * cal
            actual = row["seasonal_score"]
            if abs(expected - actual) > 0.001:
                mismatches += 1
        print(f"  {'PASS' if mismatches == 0 else 'FAIL'}: {mismatches}/100 equation mismatches")
    else:
        print(f"  SKIP: No agro_score column to verify equation")
else:
    print(f"  INFO: No rows have seasonal_score (all annuals outside window?)")

# 4. Planting window consistency
print("\n--- 4. PLANTING WINDOW CONSISTENCY ---")
for crop in seasonal["crop"].unique():
    cd = seasonal[seasonal["crop"] == crop]
    status = cd["planting_status"].iloc[0]
    nw = cd["next_window_label"].iloc[0]
    ns = cd["next_season_name"].iloc[0]
    ny = cd["next_window_year"].iloc[0]
    cs = cd["current_window_status"].iloc[0]
    print(f"  {crop}: status={status}, current={cs}, next={nw} ({ns} {int(ny) if pd.notna(ny) else '?'})")

# 5. Expected planting windows
print("\n--- 5. EXPECTED VS ACTUAL WINDOWS ---")
# Maize: next should be Oct-Nov 2026
maize_next = seasonal[seasonal["crop"] == "maize"]["next_window_label"].iloc[0]
ok1 = "Oct" in maize_next or "Nov" in maize_next
print(f"  Maize next: {maize_next} -> {'PASS' if ok1 else 'FAIL'}")

# Sorghum: next should be Jul 2027 (only one window per year)
sorghum_next = seasonal[seasonal["crop"] == "sorghum"]["next_window_label"].iloc[0]
ok2 = "Jul" in sorghum_next
print(f"  Sorghum next: {sorghum_next} -> {'PASS' if ok2 else 'FAIL'}")

# Coconut: should be IN_WINDOW (Jun-Sep)
coconut_in = seasonal[seasonal["crop"] == "coconut"]["plant_now_eligible"].all()
print(f"  Coconut IN_WINDOW: {coconut_in} -> {'PASS' if coconut_in else 'FAIL'}")

# Rice: next should be Oct-Nov 2026
rice_next = seasonal[seasonal["crop"] == "rice"]["next_window_label"].iloc[0]
ok3 = "Oct" in rice_next or "Nov" in rice_next
print(f"  Rice next: {rice_next} -> {'PASS' if ok3 else 'FAIL'}")

# Groundnut: next should be Oct-Nov 2026
gn_next = seasonal[seasonal["crop"] == "groundnut"]["next_window_label"].iloc[0]
ok4 = "Oct" in gn_next or "Nov" in gn_next
print(f"  Groundnut next: {gn_next} -> {'PASS' if ok4 else 'FAIL'}")

# Cotton: next should be Oct-Nov 2026
cot_next = seasonal[seasonal["crop"] == "cotton"]["next_window_label"].iloc[0]
ok5 = "Oct" in cot_next or "Nov" in cot_next
print(f"  Cotton next: {cot_next} -> {'PASS' if ok5 else 'FAIL'}")

# 6. Data integrity
print("\n--- 6. DATA INTEGRITY ---")
print(f"  Total rows: {len(seasonal)}")
print(f"  Unique cells: {seasonal['cell_id'].nunique()}")
print(f"  Unique crops: {seasonal['crop'].nunique()}")
print(f"  Crop types: {dict(seasonal['crop_type'].value_counts())}")
print(f"  Climate status: {dict(seasonal['climate_status'].value_counts())}")

# All annuals should be OUTSIDE_WINDOW
annuals = seasonal[seasonal["crop_type"] == "annual"]
annual_in = annuals["plant_now_eligible"].sum()
print(f"  Annuals IN_WINDOW: {annual_in} (expect 0)")

# Coconut (perennial) should be IN_WINDOW
perennial = seasonal[seasonal["crop_type"] == "perennial"]
perennial_in = perennial["plant_now_eligible"].sum()
print(f"  Perennials IN_WINDOW: {perennial_in}/{len(perennial)} (expect all)")

print("\n--- SEASONAL VALIDATION COMPLETE ---")
