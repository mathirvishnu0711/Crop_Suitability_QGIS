# PHASE 5 CURRENT-YEAR DATA PROVENANCE

**Date**: 2026-09-19

## Rainfall: CHIRPS 2.0

| Field | Value |
|---|---|
| Source | Climate Hazards Center, UCSB |
| Product | CHIRPS v2.0 Monthly |
| URL | https://data.chc.ucsb.edu/products/CHIRPS-2.0/ |
| Format | Cloud-Optimized GeoTIFF (COG) |
| Native Resolution | 0.05 degrees (~5.5 km) |
| CRS | EPSG:4326 (WGS84) |
| Units | mm/day |
| Temporal Coverage | January-August 2026 |
| Download Date | 2026-09-19 |
| Spatial Coverage | Global (cropped to Coimbatore) |
| Status | **OBSERVED** |
| Limitation | Near-real-time product; last month may be preliminary |

### Available Months

| Month | Status | Mean (mm) |
|---|---|---|
| Jan 2026 | OBSERVED | 29.8 |
| Feb 2026 | OBSERVED | 27.9 |
| Mar 2026 | OBSERVED | 30.6 |
| Apr 2026 | OBSERVED | 22.3 |
| May 2026 | OBSERVED | 140.7 |
| Jun 2026 | OBSERVED | 179.8 |
| Jul 2026 | OBSERVED | 104.9 |
| Aug 2026 | OBSERVED | 50.1 |
| Sep 2026 | NOT AVAILABLE | — |
| Oct-Dec 2026 | NOT AVAILABLE | — |

## Temperature: NASA POWER

| Field | Value |
|---|---|
| Source | NASA POWER (Prediction of Worldwide Energy Resources) |
| Product | MERRA2 reanalysis |
| URL | https://power.larc.nasa.gov/ |
| API Version | v2.10.0 |
| Native Resolution | 0.5 x 0.625 degrees (~50 km) |
| CRS | EPSG:4326 |
| Units | degrees C (T2M), mm/day (PRECTOTCORR) |
| Temporal Coverage | January-July 2026 |
| Query Date | 2026-09-19 |
| Spatial Coverage | Point (76.96E, 11.02N) — district centroid |
| Status | **OBSERVED** |
| Limitation | Reanalysis product, not direct station observations; single point used for entire district |

### Available Months

| Month | T (C) | Tmax (C) | Tmin (C) | P (mm/day) | Status |
|---|---|---|---|---|---|
| Jan 2026 | 22.1 | 31.1 | 14.3 | 2.1 | OBSERVED |
| Feb 2026 | 24.5 | 35.8 | 14.5 | 0.3 | OBSERVED |
| Mar 2026 | 28.0 | 37.5 | 18.4 | 0.5 | OBSERVED |
| Apr 2026 | 29.7 | 39.6 | 20.5 | 0.4 | OBSERVED |
| May 2026 | 27.1 | 37.0 | 22.0 | 3.5 | OBSERVED |
| Jun 2026 | 25.4 | 34.1 | 20.8 | 4.0 | OBSERVED |
| Jul 2026 | 25.4 | 33.3 | 20.7 | 2.7 | OBSERVED |
| Aug 2026 | — | — | — | — | NOT AVAILABLE |
| Sep-Dec 2026 | — | — | — | — | NOT AVAILABLE |

## Climatology Baseline

| Field | Value |
|---|---|
| Rainfall | CHIRPS 2015-2024 (10 years, monthly) |
| Temperature | NASA POWER 2015-2024 (10 years, monthly) |
| Period | 2015-2024 |
| Resolution | Upscaled from 0.05 deg to 250m grid |

## Data Processing

1. CHIRPS COGs reprojected from EPSG:4326 native to study area grid (250m, EPSG:4326)
2. NASA POWER point data applied uniformly across grid (no spatial variation)
3. Climatology computed as 10-year monthly means
4. Anomalies computed as: current_month - climatological_mean
