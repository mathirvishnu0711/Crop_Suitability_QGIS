# SUITABILITY WEIGHTING METHOD
## Phase 4A+ — Component Weighting Strategy

**Generated**: 2026-09-18 (Phase 4A+ update)

---

## Weighting Approach

### Default: Equal Weights (Baseline)

The baseline model assigns equal weight to each scored component:

| Component | Weight | Justification |
|---|---|---|
| Soil pH | 0.20 | Universal requirement for all crops |
| Rainfall | 0.20 | Critical water supply factor |
| Soil Texture | 0.20 | Determines drainage, aeration, root penetration |
| Slope | 0.20 | Controls erosion risk, water retention, mechanization |
| Temperature | 0.20 | Growing-season thermal regime |

**Total**: 1.0 (5 components)

### Rationale for Equal Weights

1. **Transparency**: Equal weights are the most defensible default when
   crop-specific weighting evidence is unavailable.

2. **No fabricated expert opinion**: Without published crop-specific
   weight matrices for Coimbatore, equal weighting avoids creating
   artificial precision.

3. **Sensitivity analysis**: Weight perturbation tests show that
   rankings are partially stable, confirming equal weights are a
   reasonable starting point.

### Why Not Arbitrary Weights?

Common pitfalls avoided:
- "pH = 30%, rainfall = 40%, soil = 30%" — These would imply precision
  not supported by published agronomic literature for these specific crops
  in Coimbatore.
- Expert survey weights — No formal expert elicitation was conducted.

---

## Rule-Based Component Completeness

**5/5 = 100%** of intended rule-based components are scored.

| # | Component | Spatial Feature | Source | Native Resolution |
|---|---|---|---|---|
| 1 | Soil pH | soil_ph_250m.tif | SoilGrids 250m | ~250m |
| 2 | Rainfall | rainfall_annual_mean_250m.tif | CHIRPS 2015-2024 | ~5km |
| 3 | Soil Texture | soil_sand + soil_clay | SoilGrids 250m | ~250m |
| 4 | Slope | slope_mean_250m.tif | Copernicus DEM | ~250m |
| 5 | Temperature | Growing-season tavg | WorldClim 2.1 | ~4.6km |

---

## Contextual / ML Features (Not in Rule Score)

| Feature | Status | Reason Not in Rules |
|---|---|---|
| Soil total nitrogen | AVAILABLE | No crop-specific soil-total-N thresholds. Authoritative sources provide fertilizer N (kg/ha), not soil-total-N (g/kg). Semantically incompatible. |
| Organic carbon | AVAILABLE | Insufficient crop-specific thresholds |
| CEC | AVAILABLE | Insufficient crop-specific thresholds |
| Bulk density | AVAILABLE | Insufficient crop-specific thresholds |
| Elevation | AVAILABLE | Captured indirectly via slope and temperature |

---

## Sensitivity Analysis Summary

Weight perturbations tested:
- Equal (1:1:1:1:1) — baseline
- pH-heavy (3:1:1:1:1)
- Rainfall-heavy (1:3:1:1:1)
- Texture-heavy (1:1:3:1:1)
- Slope-heavy (1:1:1:3:1)
- Temperature-heavy (1:1:1:1:3)
- Soil-heavy (2:1:2:1:1)
- Climate-heavy (1:2:1:1:2)

**Result**: Rankings shift under extreme perturbations (e.g., texture-heavy
boosts maize/sorghum; pH-heavy boosts rice). Top-2 crops are generally
stable (maize + coconut), but order may vary.

---
