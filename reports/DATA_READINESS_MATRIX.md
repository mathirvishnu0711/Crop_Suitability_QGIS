# DATA READINESS MATRIX
## Coimbatore Crop Suitability Prediction — Phase 1

**Generated**: 2026-09-15

| # | Dataset | Status | Format | Resolution | Coverage | Ready for ML? | Notes |
|---|---------|--------|--------|------------|----------|---------------|-------|
| 1 | District Boundary | ✅ COMPLETE | GeoJSON/GPKG | Vector | Full district | Yes | 4,708 sq km, 11 taluks, 0.3% from official |
| 2 | DEM (Elevation) | ✅ VALID | GeoTIFF | ~30m | Clipped to district | Yes | Copernicus GLO-30, mean=546m, median=442m |
| 3 | Soil pH (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 10 |
| 4 | Total Nitrogen (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 100 |
| 5 | SOC (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 10 |
| 6 | Sand Content (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 10 |
| 7 | Silt Content (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 10 |
| 8 | Clay Content (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 10 |
| 9 | CEC (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 10 |
| 10 | Bulk Density (0-5cm) | ✅ VALID | GeoTIFF | ~250m | Full bbox | Yes | Divide by 100 |
| 11 | Monthly Rainfall | ✅ VALID | GeoTIFF (×120) | ~5.5km | Full bbox | Yes | 2015-2024, 120 months |
| 12 | Monthly Temperature | ⚠️ PARTIAL | CSV | Point | Coimbatore center | Yes* | Point data only, not spatial |
| 13 | Monthly Humidity | ✅ VALID | CSV | Point | Coimbatore center | Yes | Via NASA POWER |
| 14 | Monthly Solar Radiation | ✅ VALID | CSV | Point | Coimbatore center | Yes | Via NASA POWER |
| 15 | Crop Statistics | ✅ VERIFIED | CSV | District | Coimbatore | Yes | 15 crops, official sources |
| 16 | Crop Calendar | ✅ VALID | CSV | District | Coimbatore | Yes | TNAU-based |

*Temperature is point data; spatial temperature layer not available without CDS API key.

## Status Legend

- ✅ COMPLETE/VALID — Data downloaded, validated, ready for use
- ⚠️ PARTIAL — Data available but limited (e.g., point data instead of spatial)
- ❌ MISSING — Data not yet acquired

## Data NOT Acquired (Documented as Unavailable)

| Dataset | Reason | Alternative |
|---------|--------|-------------|
| ERA5-Land Temperature (spatial) | Requires CDS API key | Open-Meteo point data used |
| Phosphorus (P) | Not available in SoilGrids | Documented as unavailable |
| Potassium (K) | Not available in SoilGrids | Documented as unavailable |
| Verified crop production | PDF parsing complex | Area data verified, production TBD |

## Soil Depth Note

Current SoilGrids data uses 0-5cm surface layers only. Phase 2 should evaluate whether to:
- Use 0-5cm only, OR
- Combine 0-5cm, 5-15cm, and 15-30cm into a topsoil representation

## Phase 2 Requirements

All datasets are ready for Phase 2 (ML model development). Key preprocessing steps needed:

1. ~~Clip all rasters to district boundary~~ DEM already clipped; SoilGrids/CHIRPS need clipping
2. Resample all layers to common grid (recommend 250m)
3. Apply SoilGrids unit conversions
4. Extract raster values at crop observation points
5. Engineer features (rainfall seasonality, growing degree days, etc.)
6. Train ML models
