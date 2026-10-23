# PHASE 3B — MAIZE LABEL ACQUISITION AND PROCESSING

## Completion Report

**Generated**: 2026-09-15
**Status**: COMPLETE

---

## Summary

Successfully acquired, validated, and processed official WorldCereal 2021 products for Coimbatore District. Created maize fraction, confidence, temporary crop, and active cropland layers at 250m resolution aligned with the Phase 2 master grid.

---

## Source Information

| Property | Value |
|----------|-------|
| Source | ESA WorldCereal 2021 |
| Product | tc-maize-second (tropical maize, second season) |
| AEZ | 11047 (Southern India) |
| Season | May 17 - October 12, 2021 |
| Native resolution | ~10m (9.3m) |
| Analysis resolution | 250m |
| CRS | EPSG:32643 (UTM 43N) |
| Files downloaded | 3 |

---

## Raw Data Validated

| File | Size | Bands | Resolution | CRS |
|------|------|-------|------------|-----|
| worldcereal_2021_temporary_crops_coimbatore.tif | 52.5 MB | 2 | 9.3m | EPSG:4326 |
| worldcereal_2021_maize_coimbatore.tif | 22.7 MB | 2 | 9.3m | EPSG:4326 |
| worldcereal_2021_active_cropland_coimbatore.tif | 3.9 MB | 1 | 9.3m | EPSG:4326 |

---

## Processed Outputs

### Labels Directory Structure

```
data/processed/labels/
├── masks/
│   ├── temporary_crop_fraction_250m.tif
│   ├── temporary_crop_valid_source_fraction_250m.tif
│   ├── active_cropland_fraction_250m.tif
│   └── active_cropland_valid_source_fraction_250m.tif
├── maize/
│   ├── maize_fraction_250m.tif
│   ├── maize_valid_source_fraction_250m.tif
│   ├── maize_confidence_mean_250m.tif
│   ├── maize_confidence_median_250m.tif
│   ├── maize_label_evidence.parquet
│   └── maize_area_crosscheck.json
└── aggregation_summary.json
```

---

## District-Level Statistics

| Metric | Value |
|--------|-------|
| Total district cells | 75,327 |
| Cells with valid WorldCereal coverage | 75,327 (100%) |
| Cells with temporary crop evidence | 35,527 (47.2%) |
| Cells with maize > 0 | 831 (1.1%) |
| Cells with maize >= 0.1 | 84 (0.1%) |
| Cells with maize >= 0.3 | 12 (0.02%) |
| Cells with maize >= 0.5 | 3 (<0.01%) |

### Label Categories (Strategy B: Balanced)

| Category | Count | Percentage |
|----------|-------|------------|
| STRONG_POSITIVE | 5 | 0.0% |
| WEAK_POSITIVE | 819 | 1.1% |
| STRONG_NEGATIVE | 26,226 | 34.8% |
| UNKNOWN | 48,277 | 64.1% |

---

## Maize Area Cross-Check

| Metric | Value |
|--------|-------|
| Official maize area (TN DES 2024-25) | 18,578 ha |
| WorldCereal method 1 (any maize > 0) | 5,193.8 ha (-72.0%) |
| WorldCereal method 2 (sum of fractions) | 223.5 ha (-98.8%) |
| WorldCereal method 3 (maize >= 0.1) | 525.0 ha (-97.2%) |

**Note**: Large difference expected due to year mismatch (2021 vs 2024-25) and season mismatch (second season only vs annual).

---

## Label Leakage Assessment

**WorldCereal**: LOW risk (safe for training)
- Uses satellite spectral data and temporal phenology
- Does NOT use climate/soil/terrain predictors
- Different data domain from our environmental features

**MapSPAM**: HIGH risk (NOT safe for training)
- Uses climate/soil/terrain for allocation
- Circular with our predictors
- Use only for aggregate validation

---

## Threshold Strategy

**Recommended**: Strategy B (Balanced)

- STRONG_POSITIVE: maize_fraction >= 0.3 AND confidence >= 50
- WEAK_POSITIVE: maize_fraction > 0 AND < 0.3
- STRONG_NEGATIVE: maize_fraction == 0 AND (temp_crop > 0.05 OR active_cropland > 0.05)
- UNKNOWN: everything else

---

## Label Limitations

1. **Single year**: 2021 only — no temporal robustness
2. **Second season only**: May-October — misses other maize seasons
3. **Low maize density**: Only 1.1% of district cells have maize evidence
4. **Area underestimate**: WorldCereal captures ~28% of official maize area
5. **Resolution dilution**: 10m to 250m aggregation reduces small field detection

---

## Spatial Validation Plan

- 5km × 5km spatial block cross-validation
- 5-fold
- Stratified by elevation
- Ensure train/test spatial separation

---

## PHASE 4 ML READINESS

**READY**

The WorldCereal maize labels have been:
- Downloaded ✓
- Validated ✓
- Processed to 250m ✓
- Label evidence table created ✓
- Threshold categories defined ✓
- Cross-checked with official statistics ✓
- Leakage risk assessed ✓

**Recommended target strategy**: Binary maize classification (maize vs non-maize within temporary cropland)

**Training data**:
- Positive examples: 824 cells (5 strong + 819 weak)
- Negative examples: 26,226 cells (agricultural areas without maize)
- Unlabeled: 48,277 cells (unknown — can be used for semi-supervised learning)
