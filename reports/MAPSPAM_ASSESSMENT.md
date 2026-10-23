# MAPSPAM ASSESSMENT
## Spatial Production Allocation Model — Coimbatore

**Generated**: 2026-09-15

---

## Overview

MapSPAM (Spatial Production Allocation Model) is developed by IFPRI. The latest version is **SPAM 2020 v2.2** (released May 2026).

---

## Data Available

| Product | Value |
|---------|-------|
| Version | SPAM 2020 v2.2 |
| Year | 2020 |
| Resolution | 10 km (5-minute grid) |
| Crops | 46 crops |
| Variables | Physical area, Harvested area, Production, Yield |
| Production systems | Total, Irrigated, Rainfed (high/low input) |
| Format | GeoTIFF, CSV |
| Source | Harvard Dataverse (doi:10.7910/DVN/SWPENT) |
| License | CC-BY-4.0 |

---

## Coimbatore-Relevant Crops in MapSPAM

MapSPAM includes the following crops relevant to Coimbatore:

| Crop | MapSPAM Code | Available Variables |
|------|--------------|---------------------|
| Maize | maize | A, H, P, Y |
| Rice | rice | A, H, P, Y |
| Cotton | cotton | A, H, P, Y |
| Groundnut | ground | A, H, P, Y |
| Sugarcane | sugarc | A, H, P, Y |
| Sorghum | sorgh | A, H, P, Y |
| Banana | banana | A, H, P, Y |
| Coconut | cocon | A, H, P, Y |

Variables: A=Physical area, H=Harvested area, P=Production, Y=Yield

---

## Scientific Limitations

### 1. Modelled Product, Not Ground Truth

MapSPAM uses a **cross-entropy allocation model** that distributes national/subnational crop statistics to grid cells based on:
- Cropland masks (satellite-derived)
- Crop suitability maps (climate + soil)
- Population density
- Infrastructure proximity

**This means MapSPAM's output is influenced by the same types of environmental predictors we use in our model.**

### 2. Coarse Resolution

- Native resolution: ~10 km (5-minute grid)
- Our analysis grid: 250m
- Ratio: 40:1 (each MapSPAM cell covers ~1,600 of our 250m cells)

**DO NOT** upsample one MapSPAM cell into hundreds of independent 250m labels.

### 3. Cross-Entropy Allocation

The model allocates statistics based on:
- Environmental suitability (climate, soil, terrain)
- Cropland probability
- Infrastructure proximity

**Circularity risk**: If we train our model on MapSPAM-derived labels using the same environmental predictors, the model may learn MapSPAM's allocation rules rather than true crop-environment relationships.

---

## Recommended Use

| Use Case | Appropriate? | Notes |
|----------|-------------|-------|
| Hard binary labels at 250m | **NO** | Would create fake independent labels |
| Crop-presence evidence | **YES** | Where MapSPAM shows high harvested area, crop is likely present |
| Coarse spatial prior | **YES** | Can constrain model predictions |
| Validation source | **YES** | For aggregate district-level validation |
| Training target (continuous) | **CAUTION** | Only with awareness of circularity risk |
| Plausibility constraint | **YES** | Can filter impossible predictions |

---

## Download Status

**NOT DOWNLOADED** due to:
- Harvard Dataverse returns 403 Forbidden for direct API access
- Global file is 753.5 MB (manageable but requires manual download)
- Country-specific files may be available

**To download**:
1. Visit https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/SWPENT
2. Download India-specific GeoTIFF files
3. Clip to Coimbatore district extent

---

## Recommendation

MapSPAM should be used as:
1. **Supporting evidence** — not primary training labels
2. **Coarse spatial prior** — where MapSPAM shows high crop area, that region likely has the crop
3. **District-level validation** — compare model predictions against MapSPAM aggregates
4. **Plausibility constraint** — filter out predictions in areas where MapSPAM shows zero crop

**DO NOT** use MapSPAM as direct pixel-level training labels at 250m resolution.

**Label strength**: C (coarse/modelled spatial evidence)
