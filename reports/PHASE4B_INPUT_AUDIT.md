# PHASE 4B INPUT AUDIT

**Generated**: 2026-09-19

---

## Spatial Features

| Property | Value |
|---|---|
| File | data/processed/features/spatial_features_250m.parquet |
| Rows | 75,327 |
| Columns | 41 |
| cell_id unique | 75,327 / 75,327 (PASS) |
| cell_id range | 455 — 147,389 |
| Duplicate cell_ids | 0 |

**Total -9999 values**: 27,296 (across feature columns — will be converted to NaN before ML)

**No NaN values**: Confirmed in raw parquet (all present as -9999 sentinel)

---

## Maize Labels

| Property | Value |
|---|---|
| File | data/processed/labels/maize/maize_label_evidence.parquet |
| Rows | 75,327 |
| Columns | 14 |
| cell_id unique | 75,327 / 75,327 (PASS) |

**maize_fraction**:
| Statistic | Value |
|---|---|
| Min | 0.0000 |
| Max | 0.7791 |
| Mean | 0.0005 |
| Cells > 0 | 831 (1.1%) |
| Cells > 0.02 | 405 (0.5%) |
| Cells > 0.05 | 213 (0.3%) |
| Cells == 0 | 74,496 (98.9%) |

**Metadata**:
| Field | Value |
|---|---|
| worldcereal_year | 2021 |
| worldcereal_season | tc-maize-second |
| source_valid_fraction_maize | 1.0 (all cells) |
| source_valid_fraction_temp | 1.0 (all cells) |
| source_valid_fraction_active | 1.0 (all cells) |

---

## Join Integrity

| Check | Result |
|---|---|
| Merged rows | 75,327 |
| Features-only cells | 0 |
| Label-only cells | 0 |
| Duplicate cell_ids after join | 0 |
| **Status** | **PASS** |

---

## Phase 2 Grid Provenance

| Property | Reference | Verified |
|---|---|---|
| CRS | EPSG:32643 | PASS |
| Dimensions | 281 x 526 | PASS |
| Resolution | 250m x 250m | PASS |
| Extent | 680750-751000 / 1130250-1261750 | PASS |

---

## Temperature Layers

| Property | Value |
|---|---|
| Directory | data/processed/climate/temperature/ |
| File count | 45 TIFs |
| Annual mean CRS | EPSG:32643 |
| Annual mean shape | 281 x 526 |

---

## Phase 4A+ Outputs

| Property | Value |
|---|---|
| Directory | data/processed/suitability/ |
| File count | 19 (TIFs + parquet) |
| Maize suitability | available |

---

## AUDIT VERDICT: PASS

All inputs validated. Ready for ML pipeline.
