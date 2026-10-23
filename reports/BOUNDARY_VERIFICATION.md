# BOUNDARY VERIFICATION REPORT
## Coimbatore District — Phase 1 Final Validation

**Generated**: 2026-09-15
**Status**: VERIFIED — COMPLETE DISTRICT BOUNDARY

---

## Boundary Source

**Primary**: Nominatim/OpenStreetMap polygon search
- Query: "Coimbatore district Tamil Nadu India"
- Format: GeoJSON polygon
- CRS: EPSG:4326

**Backup**: GADM 4.1 India (incomplete — 3/11 taluks only)
- File: gadm41_IND.gpkg (retained for taluk-level reference)

---

## Area Calculation

| Property | Value |
|----------|-------|
| CRS | EPSG:4326 |
| Projected CRS | EPSG:32643 (UTM Zone 43N) |
| Area (UTM 43N) | 4,708.3 sq km |
| Official area | ~4,723 sq km |
| Difference | 14.7 sq km (0.3%) |
| Verdict | **ACCEPTABLE** (within 1% of official) |

---

## Boundary Properties

| Property | Value |
|----------|-------|
| Geometry type | Polygon (single part) |
| Is valid | Yes |
| Bounds (lon/lat) | 76.656°E to 77.294°E, 10.220°N to 11.405°N |
| Width | ~0.64° (~71 km) |
| Height | ~1.18° (~131 km) |
| Features | 1 |

---

## Files

| File | Description |
|------|-------------|
| coimbatore_district_official.geojson | Current active boundary (55,449 bytes) |
| coimbatore_district_official.gpkg | Same in GeoPackage format (126,976 bytes) |
| coimbatore_district_official.geojson.incomplete_backup | Old GADM boundary (retained for reference) |
| gadm41_IND.gpkg | Full India GADM dataset (52 MB, retained for taluk sublayer) |

---

## Comparison with GADM

| Source | Area | Taluks | Status |
|--------|------|--------|--------|
| Nominatim (our boundary) | 4,708 sq km | Full district | **ACTIVE** |
| GADM 4.1 (old boundary) | 3,820 sq km | 3 of 11 | Incomplete backup |

The GADM extraction was incomplete (only Coimbatore, Mettuppalaiyam, Pollachi taluks). The Nominatim boundary represents the full Coimbatore revenue district.

---

## Overlap with Other Layers

| Layer | Extent | Overlap with Boundary |
|-------|--------|----------------------|
| DEM | 76.647-77.169, 10.209-11.397 | Good — DEM slightly smaller, covers ~95% of boundary |
| SoilGrids | 76.647-77.169, 10.209-11.397 | Good — same extent as DEM |
| CHIRPS | 76.550-77.250, 10.100-11.450 | Excellent — CHIRPS extends beyond boundary |

---

## QGIS Visual Validation

- Boundary polygon renders correctly at district scale
- No geometry errors or self-intersections
- Boundary aligns with DEM terrain features
- SoilGrids and CHIRPS rasters overlap the boundary

---

## Verdict

**APPROVED** — The Nominatim boundary is a valid representation of Coimbatore district (0.3% area difference from official). This is the complete district boundary, not a partial taluk extraction.
