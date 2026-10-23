# LABEL SOURCE MATRIX
## Crop-Specific Spatial Label Sources for Coimbatore

**Generated**: 2026-09-15

---

## Rating Scale

- **A** = Strong/direct spatial crop label (field-survey validated, high resolution)
- **B** = Good remote-sensing crop label (satellite-derived, validated)
- **C** = Coarse/modelled spatial evidence (modelled allocation, low resolution)
- **D** = District/statistical evidence only (no spatial detail)
- **UNAVAILABLE** = No spatial label source available

---

## Label Source Matrix

| Crop | Spatial Source | Year | Resolution | Direct Obs/Modelled | Confidence | Hard Label? | Soft Label? | Notes |
|------|---------------|------|------------|--------------------:|------------|-------------|-------------|-------|
| **Maize** | WorldCereal tc-maize-second | 2021 | 10m | Remote-sensing | 0-100 | **Yes (B)** | **Yes** | **DOWNLOADED, VALIDATED, PROCESSED.** 831 cells with maize evidence. Aggregated to 250m fraction. |
| **Maize** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Coarse allocation. Circularity risk with environmental predictors. |
| **Cotton** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Largest crop by area but no high-res product. |
| **Coconut** | TNAU mapping | Unknown | District | Remote-sensing | Unknown | No | Yes (D) | District-level only. No pixel-level data accessible. |
| **Coconut** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Perennial crop. Not captured by WorldCereal. |
| **Rice** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Very small area in Coimbatore (584 ha). |
| **Rice** | ISRO/NRSC FASAL | Annual | District | Remote-sensing | Unknown | No | Yes (D) | Operational crop forecasting, but not publicly accessible at pixel level. |
| **Groundnut** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Very small area in Coimbatore (266 ha). |
| **Sugarcane** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Perennial crop. No high-res product. |
| **Banana** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | Perennial crop. No high-res product. |
| **Sorghum** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | No dedicated RS product. |
| **Turmeric** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | No dedicated RS product. |
| **Chillies** | MapSPAM 2020 | 2020 | 10km | Modelled | 0-100 | No | Yes (C) | No dedicated RS product. |

---

## Summary

| Label Strength | Count | Crops |
|---------------|-------|-------|
| A (Strong) | 0 | — |
| B (Good RS) | 1 | Maize (WorldCereal) |
| C (Coarse/modelled) | 9 | Cotton, Coconut, Rice, Groundnut, Sugarcane, Banana, Sorghum, Turmeric, Chillies |
| D (Statistical only) | 2 | Coconut (TNAU), Rice (FASAL) |
| UNAVAILABLE | 0 | — |

---

## Key Finding

**Only maize has a defensible spatial crop label at field scale (10m resolution) from WorldCereal.**

All other crops rely on modelled allocation products (MapSPAM at 10km) or district-level statistics.

This means:
- **Maize** is the only crop suitable for supervised binary classification (maize vs non-maize)
- Other crops can only be addressed through:
  - Coarse-resolution regression (MapSPAM harvested area fraction)
  - Rule-based suitability mapping (using ecological requirements)
  - District-level statistical validation

---

## Recommendation

The initial ML prototype should focus on:

**Tier 1 (Strong labels available)**:
- Maize (WorldCereal 10m, 2021)

**Tier 2 (Weak/modelled labels)**:
- Cotton, Coconut, Rice (MapSPAM 10km, used as soft evidence only)

**Tier 3 (Insufficient labels)**:
- All other crops
