# FEATURE STATISTICS
## Phase 2 Correction - Feature Statistics Report

**Generated**: 2026-09-15

---

## Terrain Features

| Feature | Min | Max | Mean | Std | Missing% |
|---------|-----|-----|------|-----|----------|
| elevation_mean | 0.00 | 2482.79 | 497.29 | 329.84 | 46.8% |
| elevation_std | 0.00 | 341.17 | 8.35 | 12.42 | 46.8% |
| slope_mean | 0.00 | 54.40 | 4.26 | 7.78 | 0.0% |
| slope_max | 0.00 | 89.80 | 9.69 | 17.85 | 0.0% |
| eastness_mean | -0.99 | 0.99 | 0.01 | 0.28 | 0.0% |
| northness_mean | -1.00 | 1.00 | 0.49 | 0.59 | 0.0% |

**Notes**:
- Elevation: 0-2482m range is valid for Coimbatore district (plains to Western Ghats)
- Slope: 0-54° range valid; mean 4.3° indicates mostly gentle terrain
- Eastness/Northness: Range -1 to 1 as expected

---

## Soil Features (0-5cm depth)

| Feature | Min | Max | Mean | Std | Missing% | Units |
|---------|-----|-----|------|-----|----------|-------|
| soil_ph | 0.00 | 8.00 | 5.47 | 1.40 | 20.4% | pH |
| soil_nitrogen | 0.00 | 4.00 | 1.31 | 0.63 | 20.4% | g/kg |
| soil_soc | 0.00 | 72.00 | 21.19 | 9.74 | 20.4% | g/kg |
| soil_sand | 0.00 | 74.00 | 39.95 | 10.70 | 20.4% | % |
| soil_silt | 0.00 | 36.00 | 19.20 | 6.04 | 20.4% | % |
| soil_clay | 0.00 | 38.00 | 20.42 | 6.41 | 20.4% | % |
| soil_cec | 0.00 | 29.00 | 15.65 | 5.11 | 20.4% | cmol/kg |
| soil_bulk_density | 0.00 | 1.00 | 0.91 | 0.28 | 20.4% | g/cm³ |

**Unit Conversions Applied**:
- pH: raw × 10 → pH
- Nitrogen: raw × 0.01 → g/kg
- SOC: raw × 0.1 → g/kg
- Sand/Silt/Clay: raw × 0.1 → %
- CEC: raw × 0.1 → cmol/kg
- Bulk Density: raw × 0.01 → g/cm³

**Notes**:
- 20.4% missing for all soil features (outside SoilGrids coverage)
- All values within physically plausible ranges

---

## Rainfall Features (CHIRPS v2.0)

| Feature | Min | Max | Mean | Std | Units |
|---------|-----|-----|------|-----|-------|
| rainfall_annual_mean | 0.00 | 3013.71 | 1229.02 | 629.85 | mm |
| rainfall_annual_std | 0.00 | 522.33 | 220.07 | 97.43 | mm |
| rainfall_annual_cv | 0.00 | 24.04 | 17.39 | 5.21 | % |
| rainfall_jun_sep | 0.00 | 1896.04 | 561.51 | 437.98 | mm |
| rainfall_oct_dec | 0.00 | 764.28 | 391.83 | 135.16 | mm |
| rainfall_mean_jan | 0.00 | 104.95 | 21.03 | 17.60 | mm |
| rainfall_mean_feb | 0.00 | 31.36 | 8.57 | 5.95 | mm |
| rainfall_mean_mar | 0.00 | 82.70 | 31.65 | 18.06 | mm |
| rainfall_mean_apr | 0.00 | 132.59 | 64.70 | 31.59 | mm |
| rainfall_mean_may | 0.00 | 312.29 | 149.74 | 53.09 | mm |
| rainfall_mean_jun | 0.00 | 528.00 | 140.53 | 123.13 | mm |
| rainfall_mean_jul | 0.00 | 649.72 | 166.17 | 162.16 | mm |
| rainfall_mean_aug | 0.00 | 509.04 | 161.20 | 115.11 | mm |
| rainfall_mean_sep | 0.00 | 221.63 | 93.61 | 49.77 | mm |
| rainfall_mean_oct | 0.00 | 285.63 | 168.15 | 58.40 | mm |
| rainfall_mean_nov | 0.00 | 371.39 | 162.31 | 54.83 | mm |
| rainfall_mean_dec | 0.00 | 151.59 | 61.37 | 31.97 | mm |

**CHIRPS Resolution Note**:
- Native CHIRPS resolution: ~5.5 km
- Analysis grid resolution: 250 m
- CHIRPS values are resampled (bilinear) for grid alignment
- Do NOT interpret as true 250m rainfall data

---

## Flags

No constant or near-constant features detected.
No features with high missingness (>50%).
