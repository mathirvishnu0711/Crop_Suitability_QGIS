# FEATURE ALIGNMENT REPORT
## Phase 2 Correction - Automated Alignment Test

**Generated**: 2026-09-15
**Status**: PASS (final 250m features only)

---

## Master Grid Specification

| Property | Value |
|----------|-------|
| CRS | EPSG:32643 (WGS 84 / UTM Zone 43N) |
| Pixel width | 250 m |
| Pixel height | 250 m |
| Rows | 526 |
| Columns | 281 |
| Origin (top-left) | 680750.0, 1261750.0 |
| Bounds | xmin=680750, ymin=1130250, xmax=751000, ymax=1261750 |
| Total pixels | 147,806 |
| District cells | 75,327 |

---

## Alignment Test Results

### Final 250m Features (PASS)

All final feature layers match the master grid:

- **CRS**: EPSG:32643 ✓
- **Dimensions**: 281 × 526 pixels ✓
- **Bounds**: Identical to master grid ✓
- **Pixel size**: 250m × 250m ✓

**Files tested**: 171 final feature rasters
**Result**: ALL PASS

### Intermediate 30m Files (Not Tested)

High-resolution intermediate files in `data/processed/terrain/` are not required to match the 250m grid. They are:

- elevation_30m.tif
- slope_30m.tif
- aspect_30m.tif
- eastness_30m.tif
- northness_30m.tif

These files are inputs to the aggregation process and are retained for reference only.

---

## Conclusion

All final Phase 2 feature layers are correctly aligned to the EPSG:32643 / 250m master analysis grid.
