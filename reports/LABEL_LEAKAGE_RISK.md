# LABEL LEAKAGE RISK ASSESSMENT
## Circularity and Data Leakage in Crop Label Sources

**Generated**: 2026-09-15

---

## What is Label Leakage?

Label leakage (circularity) occurs when the label source itself was created using the same types of environmental predictors that the model uses. This can cause the model to learn the label generation rules rather than true crop-environment relationships.

---

## Risk Assessment by Source

### 1. WorldCereal Maize Product

| Aspect | Details |
|--------|---------|
| How target was created | Sentinel-2 satellite imagery + ML classification |
| Environmental inputs used | Spectral indices (NDVI, EVI), temporal features, phenology |
| Overlap with our predictors | **MINIMAL** — WorldCereal uses spectral/temporal features, not climate/soil/terrain |
| Leakage risk | **LOW** |
| Recommendation | **Safe for training** — different data domain (satellite imagery vs environmental predictors) |

**Rationale**: WorldCereal uses satellite spectral data and temporal phenology features. Our predictors are environmental (climate, soil, terrain). These are fundamentally different data domains. The model cannot "cheat" by learning from spectral features it doesn't have access to.

### 2. MapSPAM 2020

| Aspect | Details |
|--------|---------|
| How target was created | Cross-entropy allocation of statistics using: cropland masks, crop suitability maps (climate + soil), population density, infrastructure |
| Environmental inputs used | **Climate, soil, terrain suitability** + cropland probability + socioeconomic factors |
| Overlap with our predictors | **HIGH** — MapSPAM uses climate, soil, and terrain to allocate crop areas |
| Leakage risk | **HIGH** |
| Recommendation | **NOT safe for direct training** — use only as supporting evidence/validation |

**Rationale**: MapSPAM's allocation algorithm explicitly uses climate suitability, soil properties, and terrain to distribute crop statistics. If we train our model on MapSPAM labels using the same environmental predictors, the model will learn MapSPAM's allocation rules, not real crop-environment relationships.

### 3. District Statistics (TN DES)

| Aspect | Details |
|--------|---------|
| How target was created | Government crop surveys and reporting |
| Environmental inputs used | None (statistical reporting) |
| Overlap with our predictors | **NONE** |
| Leakage risk | **NONE** |
| Recommendation | **Safe for aggregate validation** — no pixel-level training possible |

### 4. TNAU Coconut Mapping

| Aspect | Details |
|--------|---------|
| How target was created | Remote sensing interpretation |
| Environmental inputs used | Spectral features |
| Overlap with our predictors | **MINIMAL** |
| Leakage risk | **LOW** |
| Recommendation | **Safe for training** if pixel-level data were available (currently only district-level) |

---

## Risk Matrix

| Source | Leakage Risk | Safe for Training? | Safe for Validation? |
|--------|-------------|--------------------|--------------------|
| WorldCereal Maize | LOW | YES | YES |
| MapSPAM | HIGH | **NO** | YES (aggregate) |
| District Statistics | NONE | NO (no pixel data) | YES |
| TNAU Mapping | LOW | YES (if pixel data) | YES |

---

## Mitigation Strategies

### For MapSPAM (High Risk)

1. **Do NOT use as direct training labels**
2. Use as **spatial prior** — constrain predictions to areas where MapSPAM shows non-zero crop
3. Use for **district-level validation** — compare aggregated predictions against MapSPAM totals
4. Use as **plausibility filter** — eliminate predictions in areas with zero MapSPAM crop

### For WorldCereal (Low Risk)

1. **Safe for training** — different data domain
2. Use confidence layer to **weight training samples**
3. Aggregate to 250m as **continuous fraction**, not binary
4. Acknowledge **single-year limitation** (2021 only)

---

## Conclusion

**WorldCereal maize product is the only safe spatial label source for supervised training.**

MapSPAM should be treated as contextual evidence only, not training labels.

This constraint severely limits the scope of supervised crop classification to:
- Maize binary classification (maize vs non-maize within temporary crops)
