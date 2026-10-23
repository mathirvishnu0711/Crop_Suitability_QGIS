# PHASE 3 COMPLETION REPORT
## Spatial Crop Label Discovery and Target Design

**Generated**: 2026-09-15
**Status**: PHASE 3 COMPLETE (Strategy Defined, Data Download Pending)

---

## Executive Summary

Phase 3 investigated spatial crop label sources for Coimbatore District to enable ML-based crop suitability prediction. The investigation reveals that **only maize has a defensible high-resolution spatial crop label** from ESA WorldCereal (10m, 2021). All other crops rely on coarse modelled products (MapSPAM at 10km) or district-level statistics.

The recommended initial ML prototype is **maize binary classification** (maize vs non-maize within temporary cropland).

---

## Candidate Crops

From verified government statistics (TN DES 2024-25, Coimbatore District Website):

| Crop | Area (ha) | Source | Relevance |
|------|-----------|--------|-----------|
| Coconut | 85,831 | District Website | Very High |
| Cotton | 94,047 | TN DES 2024-25 | Very High |
| Maize | 18,578 | TN DES 2024-25 | Very High |
| Chillies | 3,302 | TN DES 2024-25 | Moderate |
| Turmeric | 1,474 | TN DES 2024-25 | Moderate |
| Rice | 584 | TN DES 2024-25 | Low |
| Groundnut | 266 | TN DES 2024-25 | Low |

---

## Spatial Label Sources Investigated

### ESA WorldCereal

| Property | Value |
|----------|-------|
| Product | tc-maize-second (tropical maize season) |
| Resolution | 10m |
| Year | 2021 |
| Coverage | Global, AEZ 11047 covers Coimbatore |
| Classification | Binary (0/100) + confidence (0-100) |
| Label strength | B (good remote-sensing crop label) |
| Download status | NOT DOWNLOADED (6.6 GB file, timed out) |
| Leakage risk | LOW (satellite spectral data, not our predictors) |

### MapSPAM 2020 v2.2

| Property | Value |
|----------|-------|
| Resolution | 10km (5-minute grid) |
| Year | 2020 |
| Coverage | Global, 46 crops |
| Label strength | C (coarse/modelled spatial evidence) |
| Download status | NOT DOWNLOADED (Harvard Dataverse 403) |
| **CRITICAL** | **HIGH leakage risk** — uses climate/soil/terrain |

### ISRO/NRSC

| Property | Value |
|----------|-------|
| Products | FASAL, CHAMAN |
| Resolution | District-level |
| Label strength | D (statistical only) |
| Access | Not publicly accessible at pixel level |

---

## Label Source Matrix

| Crop | WorldCereal | MapSPAM | ISRO/NRSC | Overall |
|------|------------|---------|-----------|---------|
| Maize | B (10m) | C (10km) | D | **Best available** |
| Cotton | — | C (10km) | D | Weak |
| Coconut | — (perennial) | C (10km) | D | Weak |
| Rice | — | C (10km) | D | Very weak |
| Others | — | C (10km) | D | Very weak |

---

## Leakage Risk Assessment

| Source | Risk Level | Safe for Training? |
|--------|-----------|-------------------|
| WorldCereal | LOW | YES |
| MapSPAM | **HIGH** | **NO** (circularity) |
| District Stats | NONE | NO (no pixel data) |

**Critical**: MapSPAM cannot be used for pixel-level training due to circularity with environmental predictors.

---

## Recommended Target Strategy

### Primary: Supervised Maize Classification

**Target**: Binary (maize present / maize absent)

**Training data**:
- Positive: WorldCereal tc-maize-second maize=100 pixels
- Negative: WorldCereal active_cropland=100 AND maize=0 pixels
- Excluded: Non-cropland, unknown areas

**Spatial validation**: 5km × 5km block cross-validation

### Alternative: Soft Target / Regression

**Target**: Continuous (harvested area fraction from MapSPAM)

**Use case**: If MapSPAM is used with acknowledged limitations

---

## Negative Sample Strategy

| Category | Source | Use |
|----------|--------|-----|
| Positive | WorldCereal maize=100 | Training |
| Negative (agricultural) | WorldCereal cropland=1, maize=0 | Training |
| Unknown | Non-cropland areas | Excluded |

**Principle**: Model should learn "maize vs other crops", not "maize vs forest".

---

## Spatial Validation Plan

- 5km × 5km spatial blocks
- 5-fold cross-validation with spatial separation
- Stratified by elevation zones
- Report: accuracy, precision, recall, F1, AUC-ROC

---

## Files Created

```
reports/
├── CANDIDATE_CROP_LIST.md
├── MAIZE_LABEL_ASSESSMENT.md
├── MAPSPAM_ASSESSMENT.md
├── LABEL_SOURCE_MATRIX.md
├── LABEL_LEAKAGE_RISK.md
├── NEGATIVE_SAMPLE_STRATEGY.md
├── SPATIAL_VALIDATION_PLAN.md
├── PHASE3_LABEL_STRATEGY.md
└── PHASE3_COMPLETION_REPORT.md

data/raw/crop_labels/
├── worldcereal/
│   └── WorldCereal_AEZ.geojson (AEZ boundaries)
└── mapspam/ (empty - pending download)
```

---

## Blockers

| Blocker | Impact | Workaround |
|---------|--------|------------|
| WorldCereal file size (6-15 GB) | Cannot download on laptop | Use web interface at hub.esa-worldcereal.org |
| MapSPAM access (403) | Cannot download | Manual browser download from Harvard Dataverse |
| No multi-year labels | Single year only | Acknowledge limitation |

---

## What Was NOT Achieved

1. **No pixel-level crop labels created** — pending data download
2. **No crop-specific feature stacks** — pending label data
3. **No model training** — not started (as instructed)

---

## Phase 4 Readiness

| Requirement | Status |
|-------------|--------|
| Environmental predictors (X) | READY (31 features, 250m grid) |
| Spatial crop labels (y) | **NOT READY** — pending WorldCereal download |
| Label strategy | DEFINED (maize binary classification) |
| Validation plan | DEFINED (spatial block CV) |
| Leakage mitigation | DEFINED (avoid MapSPAM for training) |

**PHASE 4 ML READINESS**: NOT READY

**Reason**: Spatial crop labels not yet downloaded and processed. The WorldCereal maize product (10m, 2021) needs to be downloaded, clipped to Coimbatore, and aggregated to 250m grid before training can begin.

---

## Next Steps

1. Download WorldCereal tc-maize-second for AEZ 11047 via web interface
2. Clip to Coimbatore district boundary
3. Aggregate 10m → 250m (fraction, not binary)
4. Create maize_fraction_250m.tif
5. Create spatial_features_with_labels.parquet
6. Implement spatial block CV
7. Proceed to Phase 4 ML training

---

**STOPPED.** Awaiting data download and Phase 4 instructions.
