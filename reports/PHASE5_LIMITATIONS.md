# PHASE 5 LIMITATIONS

**Date**: 2026-09-19

## 1. Incomplete 2026 Data

- **Rainfall**: Only January-August 2026 available (8/12 months)
- **Temperature**: Only January-July 2026 available (7/12 months)
- September-December 2026 are treated as CLIMATOLOGY-BASED (not OBSERVED)
- Full-year 2026 assessment will improve as more months become available

## 2. Coarse Climate Resolution

- CHIRPS native resolution: ~5.5 km (0.05 degrees)
- NASA POWER temperature: ~50 km (reanalysis grid)
- Temperature applied uniformly across the 250m grid (no spatial variation captured)
- Local microclimates, elevation effects, and rain shadow areas not represented
- The 250m grid resolution is finer than the climate data can support

## 3. No Forecasts Used

- All future months (Sep-Dec 2026) use climatological expectations
- No seasonal forecasts (e.g., IOD, ENSO) were incorporated
- Labeled as CLIMATOLOGY-BASED where applicable

## 4. Irrigation Not Represented

- The current-year climate assessment assumes rainfed conditions
- Areas with assured irrigation may have different planting suitability
- No irrigation infrastructure data available

## 5. Extreme Events Not Captured

- Individual extreme rainfall events may be smoothed in monthly aggregates
- Heat waves, cold spells, and dry spells within months not represented
- Flood and drought impacts not explicitly modeled

## 6. Soil Moisture Not Available

- No current soil moisture data (e.g., SMAP, ESA CCI) was incorporated
- Soil moisture is critical for planting decisions but not available at required resolution

## 7. Coconut Adaptation

- Coconut is perennial; annual planting-window logic does not fully apply
- Current-season assessment for coconut reflects ongoing growing conditions, not planting windows

## 8. Single-Point Temperature

- NASA POWER data queried for district centroid (76.96E, 11.02N)
- Temperature assumed uniform across the district
- Western highlands may be cooler; eastern plains may be warmer

## 9. Climatology Baseline Period

- Climatology based on 2015-2024 (10 years)
- This period may not capture long-term climate trends fully
- CHIRPS climatology files were upscaled from native 0.05 deg to 250m grid

## 10. Current-Season vs Long-Term Separation

- Phase 5 seasonal suitability is SEPARATE from Phase 4A+ long-term agronomic suitability
- Both scores are preserved and not collapsed into one number
- Users should interpret both scores for complete assessment
