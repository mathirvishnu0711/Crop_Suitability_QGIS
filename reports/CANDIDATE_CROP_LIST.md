# CANDIDATE CROP LIST
## Coimbatore District — Phase 3 Label Discovery

**Generated**: 2026-09-15

---

## Evidence Sources

- **TN DES 2024-25**: Official Tamil Nadu crop statistics
- **Coimbatore District Website**: District-level crop data
- **TNAU Agritech Portal**: Crop calendar and agronomic information
- **Tamil Nadu Season and Crop Report 2024-25**: State-level statistics

---

## Candidate Crops

### 1. Coconut

| Property | Value |
|----------|-------|
| Crop type | Perennial (tree plantation) |
| Season(s) | Year-round (planting Jun-Sep) |
| Area (Coimbatore) | 85,831 ha (verified) |
| Area (Tamil Nadu) | 504,000 ha |
| Relevance | **Very High** — largest plantation crop in district |
| TNAU evidence | Major crop, 44% of gross cropped area |
| Candidate spatial label sources | TNAU coconut mapping (district-level shapefiles), Sentinel-2 time series, WorldCereal permanent crop exclusion |
| Notes | Perennial crop — NOT captured by WorldCereal temporary crop products |

### 2. Maize

| Property | Value |
|----------|-------|
| Crop type | Annual (cereal) |
| Season(s) | Kharif (Jun-Oct), Rabi (Oct-Feb), Summer (Feb-May) |
| Area (Coimbatore) | 18,578 ha (verified, TN DES 2024-25) |
| Area (Tamil Nadu) | 485,420 ha (8th in India) |
| Relevance | **Very High** — most extensive crop in district |
| TNAU evidence | Major crop, hybrid varieties recommended |
| Candidate spatial label sources | **WorldCereal tc-maize-second** (10m, 2021), MapSPAM (10km) |
| Notes | WorldCereal has explicit maize product for tropical regions |

### 3. Cotton

| Property | Value |
|----------|-------|
| Crop type | Annual (fiber crop) |
| Season(s) | Kharif (Jun-Jan), Rabi (Oct-Jul) |
| Area (Coimbatore) | 94,047 ha (verified, TN DES 2024-25) |
| Area (Tamil Nadu) | 102,000 ha |
| Relevance | **Very High** — largest non-food crop by area |
| TNAU evidence | BT cotton widely grown, long duration |
| Candidate spatial label sources | MapSPAM (10km), ISRO/NRSC crop mapping |
| Notes | No dedicated WorldCereal product for cotton |

### 4. Rice (Paddy)

| Property | Value |
|----------|-------|
| Crop type | Annual (cereal) |
| Season(s) | Kharif (Jun-Nov), Rabi (Oct-Mar) |
| Area (Coimbatore) | 584 ha (verified, TN DES 2024-25) |
| Area (Tamil Nadu) | 2,157,755 ha (69% of cereals) |
| Relevance | **Moderate** — small area in Coimbatore but major in TN |
| TNAU evidence | Main rice season in wet areas |
| Candidate spatial label sources | ISRO/NRSC FASAL rice maps, MapSPAM (10km) |
| Notes | Very small area in Coimbatore; more relevant for TN-level models |

### 5. Groundnut

| Property | Value |
|----------|-------|
| Crop type | Annual (oilseed) |
| Season(s) | Kharif (Jun-Oct), Rabi (Oct-Feb) |
| Area (Coimbatore) | 266 ha (verified, TN DES 2024-25) |
| Area (Tamil Nadu) | 77,000 ha |
| Relevance | **Low-Moderate** — small area in Coimbatore |
| TNAU evidence | Virginia and Spanish varieties grown |
| Candidate spatial label sources | MapSPAM (10km) |
| Notes | Very small area in Coimbatore |

### 6. Turmeric

| Property | Value |
|----------|-------|
| Crop type | Annual (spice) |
| Season(s) | Kharif (May-Jan) |
| Area (Coimbatore) | 1,474 ha (verified, TN DES 2024-25) |
| Relevance | **Moderate** — important spice crop |
| TNAU evidence | Long duration, economically important |
| Candidate spatial label sources | MapSPAM (10km) |
| Notes | No dedicated remote sensing product |

### 7. Jowar (Sorghum)

| Property | Value |
|----------|-------|
| Crop type | Annual (cereal) |
| Season(s) | Kharif (Jun-Oct) |
| Area (Coimbatore) | Not extracted from PDF |
| Relevance | **Moderate** — drought tolerant, grown in rainfed areas |
| TNAU evidence | 16% of gross cropped area (DAP report) |
| Candidate spatial label sources | MapSPAM (10km) |
| Notes | No dedicated remote sensing product |

### 8. Banana

| Property | Value |
|----------|-------|
| Crop type | Perennial (300-365 days) |
| Season(s) | Year-round planting (Jun-Aug) |
| Area (Coimbatore) | Not extracted from PDF |
| Relevance | **High** — major commercial crop |
| TNAU evidence | Grand Naine and Robusta varieties |
| Candidate spatial label sources | TNAU horticulture mapping, Sentinel-2 time series |
| Notes | Perennial — NOT captured by WorldCereal temporary crop products |

### 9. Sugarcane

| Property | Value |
|----------|-------|
| Crop type | Perennial (365-420 days) |
| Season(s) | Annual crop (Jan-Feb planting) |
| Area (Coimbatore) | Not extracted from PDF |
| Relevance | **High** — major commercial crop |
| TNAU evidence | Requires assured irrigation |
| Candidate spatial label sources | MapSPAM (10km), ISRO/NRSC |
| Notes | Perennial — NOT captured by WorldCereal temporary crop products |

### 10. Chillies

| Property | Value |
|----------|-------|
| Crop type | Annual (spice) |
| Season(s) | Kharif (Jun-Oct) |
| Area (Coimbatore) | 3,302 ha (verified, TN DES 2024-25) |
| Relevance | **Moderate** — important spice crop |
| TNAU evidence | Multiple harvests possible |
| Candidate spatial label sources | MapSPAM (10km) |
| Notes | No dedicated remote sensing product |

---

## Summary

| Crop | Area (ha) | Relevance | WorldCereal | MapSPAM | Spatial Label Feasibility |
|------|-----------|-----------|-------------|---------|---------------------------|
| Coconut | 85,831 | Very High | No (perennial) | Yes (10km) | Low — no high-res product |
| Maize | 18,578 | Very High | **Yes (10m)** | Yes (10km) | **High** — WorldCereal maize |
| Cotton | 94,047 | Very High | No | Yes (10km) | Medium — MapSPAM only |
| Rice | 584 | Low | No | Yes (10km) | Low — very small area |
| Groundnut | 266 | Low | No | Yes (10km) | Low — very small area |
| Turmeric | 1,474 | Moderate | No | Yes (10km) | Low — no RS product |
| Jowar | Unknown | Moderate | No | Yes (10km) | Low — no RS product |
| Banana | Unknown | High | No (perennial) | Yes (10km) | Low — no high-res product |
| Sugarcane | Unknown | High | No (perennial) | Yes (10km) | Low — no high-res product |
| Chillies | 3,302 | Moderate | No | Yes (10km) | Low — no RS product |

---

## Key Finding

**Only maize has a dedicated high-resolution (10m) spatial crop label product from WorldCereal.**

All other crops rely on:
- MapSPAM (10km resolution, modelled)
- District-level statistics (no spatial detail)
- No crop-specific remote sensing products at field scale

This severely limits the scope of supervised ML crop classification for Coimbatore.
