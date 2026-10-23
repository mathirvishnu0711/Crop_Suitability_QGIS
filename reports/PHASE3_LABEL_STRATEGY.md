# PHASE 3 LABEL STRATEGY
## Spatial Crop Label Discovery and Target Design

**Generated**: 2026-09-15

---

## Executive Summary

Phase 3 investigated spatial crop label sources for Coimbatore District. The investigation reveals that **only maize has a defensible high-resolution spatial crop label** from ESA WorldCereal (10m, 2021). All other crops rely on coarse modelled products (MapSPAM at 10km) or district-level statistics.

This severely constrains the initial ML prototype to **maize binary classification** (maize vs non-maize within temporary cropland).

---

## Candidate Crops Investigated

| Crop | Area (ha) | Spatial Label Source | Label Strength |
|------|-----------|---------------------|----------------|
| Coconut | 85,831 | MapSPAM (10km) | C (coarse) |
| Maize | 18,578 | **WorldCereal (10m)** | **B (good RS)** |
| Cotton | 94,047 | MapSPAM (10km) | C (coarse) |
| Rice | 584 | MapSPAM (10km) | C (coarse) |
| Groundnut | 266 | MapSPAM (10km) | C (coarse) |
| Sugarcane | Unknown | MapSPAM (10km) | C (coarse) |
| Banana | Unknown | MapSPAM (10km) | C (coarse) |
| Sorghum | Unknown | MapSPAM (10km) | C (coarse) |
| Turmeric | 1,474 | MapSPAM (10km) | C (coarse) |
| Chillies | 3,302 | MapSPAM (10km) | C (coarse) |

---

## Spatial Label Sources

### ESA WorldCereal

| Property | Value |
|----------|-------|
| Product | tc-maize-second (tropical maize season) |
| Resolution | 10m |
| Year | 2021 |
| Coverage | Global (AEZ 11047 covers Coimbatore) |
| Classification | Binary (0/100) + confidence (0-100) |
| Download status | **NOT DOWNLOADED** — Zenodo files too large (6.6 GB), timed out |
| Access method | Zenodo direct download or openEO API |
| Label strength | B (good remote-sensing crop label) |

### MapSPAM 2020 v2.2

| Property | Value |
|----------|-------|
| Resolution | 10km (5-minute grid) |
| Year | 2020 |
| Coverage | Global, 46 crops |
| Variables | Physical area, Harvested area, Production, Yield |
| Download status | **NOT DOWNLOADED** — Harvard Dataverse 403 Forbidden |
| Access method | Harvard Dataverse manual download |
| Label strength | C (coarse/modelled spatial evidence) |
| **CRITICAL** | Modelled product using climate/soil/terrain — circularity risk |

### ISRO/NRSC

| Property | Value |
|----------|-------|
| Products | FASAL crop forecasting, CHAMAN horticulture mapping |
| Resolution | District-level or coarser |
| Access | Not publicly accessible at pixel level |
| Label strength | D (statistical only) |

---

## Leakage Risk Assessment

| Source | Leakage Risk | Reason |
|--------|-------------|--------|
| WorldCereal | **LOW** | Uses satellite spectral data, not our environmental predictors |
| MapSPAM | **HIGH** | Uses climate/soil/terrain suitability to allocate crop statistics |
| District Stats | NONE | No pixel-level data available |

**Critical finding**: MapSPAM cannot be used for direct pixel-level training due to circularity risk with environmental predictors.

---

## Recommended Target Strategy

### Strategy A — Supervised Maize Classification (RECOMMENDED)

**Target**: Binary (maize present / maize absent within temporary cropland)

**Data**:
- Positive: WorldCereal tc-maize-second maize=100 pixels
- Negative: WorldCereal active_cropland=100 AND maize=0 pixels
- Excluded: Non-cropland areas

**Feasibility**: HIGH (if WorldCereal data is downloaded)

### Strategy B — Soft Target / Occurrence Intensity (ALTERNATIVE)

**Target**: Continuous (harvested area fraction from MapSPAM)

**Use case**: If MapSPAM data is downloaded and circularity is acknowledged

**Caution**: Must be treated as regression target with uncertainty, not ground truth

### Strategy C — Hybrid Suitability Approach (FUTURE)

**Target**: Rule-derived suitability classes based on:
- Crop ecological requirements (from TNAU crop calendar)
- Environmental predictors (our 31 features)
- District statistics (area proportions)

**Note**: These are pseudo-labels, not observed ground truth

---

## What Was NOT Achieved

1. **WorldCereal data not downloaded** — Zenodo files too large (6-15 GB), download timed out
2. **MapSPAM data not downloaded** — Harvard Dataverse returned 403 Forbidden
3. **No pixel-level crop labels created** — pending data download
4. **No crop-specific feature stacks created** — pending label data

---

## Blockers

| Blocker | Impact | Workaround |
|---------|--------|------------|
| WorldCereal file size (6-15 GB) | Cannot download on laptop | Use openEO API or web interface |
| MapSPAM access (403 Forbidden) | Cannot download | Manual browser download |
| No multi-year crop labels | Single year only (2021) | Acknowledge limitation |

---

## Next Steps (Pending Data Access)

1. Download WorldCereal tc-maize-second for AEZ 11047 via web interface
2. Clip to Coimbatore district boundary
3. Aggregate 10m → 250m (fraction, not binary)
4. Create maize_fraction_250m.tif
5. Create training/test split with spatial block CV
6. Proceed to Phase 4 ML training

---

## Conclusion

The spatial label landscape for Coimbatore is constrained:
- **Maize** is the only crop with defensible high-resolution spatial labels
- All other crops rely on coarse modelled products
- The initial ML prototype should focus on **maize binary classification**
- Scientific integrity requires acknowledging label limitations

**Phase 3 status**: STRATEGY DEFINED, AWAITING DATA DOWNLOAD
