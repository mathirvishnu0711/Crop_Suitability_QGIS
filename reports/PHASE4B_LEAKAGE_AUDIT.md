# PHASE 4B LEAKAGE AUDIT

**Generated**: 2026-09-19

---

## Predictor Variables Used

| Category | Count | Variables |
|---|---|---|
| Terrain | 6 | elevation_mean/std, slope_mean/max, eastness_mean, northness_mean |
| Soil | 8 | pH, N, SOC, sand, silt, clay, CEC, bulk_density |
| Rainfall monthly | 12 | jan-dec monthly means |
| Rainfall summary | 5 | annual_mean/std, annual_CV, jun_sep, oct_dec |
| Temperature | 15 | annual mean, min/max climatology, monthly jan-dec |
| **Total** | **46** | |

## Variables EXCLUDED (Leakage Prevention)

| Variable | Reason |
|---|---|
| maize_fraction | TARGET — not a predictor |
| maize classification | Derived from target |
| maize confidence | Derived from target |
| temporary_crop_fraction | Cropland mask only |
| active_cropland_fraction | Cropland mask only |
| WorldCereal metadata | Source metadata |
| Phase 4A maize suitability | Separate model |
| crop ranking | Phase 4A output |
| best_crop | Phase 4A output |
| ranking_margin | Phase 4A output |
| ranking_confidence | Phase 4A output |
| cell_id / coordinates | Only used for spatial blocking |

## Cropland Layer Usage

Agricultural layers used ONLY for:
- Modelling population definition (training mask)
- Agricultural masking of prediction output
- NOT as predictive features

## Verdict

**NO LEAKAGE DETECTED**
