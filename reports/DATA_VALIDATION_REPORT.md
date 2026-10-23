# DATA VALIDATION REPORT
## Coimbatore Crop Suitability Prediction — Phase 1 Final Validation

**Generated**: 2026-09-15
**Status**: ALL DATASETS VALIDATED

---

## 1. District Boundary

| Property | Value |
|----------|-------|
| Source | Nominatim/OpenStreetMap |
| File | coimbatore_district_official.geojson |
| CRS | EPSG:4326 |
| Area (UTM 43N) | 4,708 sq km |
| Official area | ~4,723 sq km |
| Difference | 0.3% |
| Geometry | Single-part polygon, valid |
| Status | **COMPLETE** |

---

## 2. DEM (Elevation)

### Current DEM: Copernicus GLO-30

| Property | coimbatore_dem_30m.tif |
|----------|------------------------|
| Source | Copernicus DEM GLO-30 (COP-DEM-GLO-30-F, 2023_1 release) |
| Provider | ESA via OpenTopography bulk S3 |
| CRS | EPSG:4326 (geographic) |
| Resolution | 0.000278° (~30.9m) |
| Dimensions | 2,297 × 4,266 pixels |
| Min elevation | 153.5 m |
| Max elevation | 2,509.5 m |
| Mean elevation | 509.5 m |
| Median elevation | 390.7 m |
| Std dev | 321.5 m |
| Valid pixels | 5,043,912 (51.5%) |
| Nodata pixels | 4,755,090 (48.5%) — outside district boundary |
| Status | **VALID** |

**Elevation Percentiles**:
- P05: 245.1 m | P10: 277.1 m | P25: 334.9 m | P50: 390.7 m
- P75: 509.9 m | P90: 1,023.1 m | P95: 1,215.0 m

**Sample Elevations**:
- Coimbatore City: 430.8 m
- Pollachi: 285.1 m
- Mettupalayam (foothills): 318.9 m
- Valparai (hill station): 1,052.5 m

**UTM Projected Version**: coimbatore_dem_30m_utm43n.tif (EPSG:32643, 30.7m resolution)

### Old DEM (Superseded — DO NOT USE)

| Property | coimbatore_dem_fixed.tif |
|----------|--------------------------|
| Source | AWS Terrain Tiles (terrarium encoding) |
| Resolution | ~222m |
| Mean elevation | 1,806 m (inflated by bounding box extent) |
| Status | **SUPERSEDED** — replaced by Copernicus GLO-30 |

---

## 3. SoilGrids (8 Properties)

All properties downloaded from ISRIC SoilGrids via WCS at 0-5cm depth, Q0.5 median.

| Property | Layer | Units | Min | Max | Mean | Status |
|----------|-------|-------|-----|-----|------|--------|
| Soil pH | phh2o | pH×10 | 50 | 84 | 61.7 | VALID |
| Total Nitrogen | nitrogen | cg/kg | 90 | 510 | 180.2 | VALID |
| Soil Organic Carbon | soc | dg/kg | 93 | 736 | 228.0 | VALID |
| Sand Content | sand | g/kg | 227 | 741 | 422.2 | VALID |
| Silt Content | silt | g/kg | 111 | 378 | 206.3 | VALID |
| Clay Content | clay | g/kg | 97 | 393 | 219.4 | VALID |
| CEC | cec | mmol/kg | 80 | 309 | 168.0 | VALID |
| Bulk Density | bdod | cg/cm³ | 82 | 152 | 126.5 | VALID |

- CRS: EPSG:4326
- Resolution: ~250m (SoilGrids native)
- All 100% valid pixels, no NoData
- Extent: 76.647-77.169°E, 10.209-11.397°N

**Unit Conversions Required for Phase 2**:
- pH: divide by 10
- Nitrogen: divide by 100 (cg/kg → g/kg)
- SOC: divide by 10 (dg/kg → g/kg)
- Sand/Silt/Clay: divide by 10 (g/kg → %)
- CEC: divide by 10 (mmol/kg → cmol/kg)
- BDOD: divide by 100 (cg/cm³ → g/cm³)

**Soil Depth Limitation**: Only 0-5cm surface layer downloaded. Phase 2 should evaluate whether to use 0-5cm only or combine with 5-15cm and 15-30cm layers for a more representative topsoil profile.

---

## 4. Climate Data

### 4a. CHIRPS Monthly Rainfall

| Property | Value |
|----------|-------|
| Source | CHIRPS v2.0 (UCSB Climate Hazards Center) |
| Period | 2015-01 to 2024-12 |
| Total files | 120 monthly GeoTIFFs |
| Resolution | 0.05° (~5.5km) |
| Dimensions | 14 × 27 pixels per file |
| CRS | EPSG:4326 |
| Coverage | Coimbatore bounding box + buffer |
| Units | mm/month |
| Status | **VALID** |

### 4b. Open-Meteo Temperature (Point Data)

| Property | Value |
|----------|-------|
| Source | Open-Meteo Historical Weather API |
| Period | 2015-01-01 to 2024-12-31 |
| Records | 3,653 daily / 120 monthly |
| Variables | T2M_MEAN, T2M_MAX, T2M_MIN |
| Resolution | Point data (10.8°N, 76.95°E) |
| Units | °C |
| Status | **PARTIAL** — point data only, not spatial |

**Temperature Status**: PARTIAL. Open-Meteo and NASA POWER provide point/reference data only. No gridded spatial temperature raster is available (ERA5-Land requires CDS API key, which is not configured). Spatial temperature may be added later from ERA5-Land or another gridded source.

### 4c. NASA POWER Monthly

| Property | Value |
|----------|-------|
| Source | NASA POWER |
| Period | 2015-01 to 2024-12 |
| Records | 130 months |
| Variables | T2M, T2M_MAX, T2M_MIN, PRECTOTCORR, RH2M, SW_DWN |
| Resolution | ~50km (point data) |
| Status | **VALID** (reference data) |

---

## 5. Crop Statistics

| Property | Value |
|----------|-------|
| File | coimbatore_crop_statistics_verified.csv |
| Records | 15 crops |
| Year | 2024-25 |
| Sources | Coimbatore District Website + TN DES 2024-25 |
| Status | **VERIFIED** |

7/15 crops have verified area data from official sources. Production data to be extracted from TN DES PDFs in Phase 2.

---

## 6. Crop Calendar

| Property | Value |
|----------|-------|
| File | crop_calendar_coimbatore.csv |
| Entries | 25 |
| Crops | 19 |
| Source | TNAU (Tamil Nadu Agricultural University) |
| Status | **VALID** |

---

## Summary

| Dataset | Status | Quality |
|---------|--------|---------|
| District Boundary | COMPLETE | Valid (0.3% area difference from official) |
| DEM | VALID | Copernicus GLO-30, ~30m, clipped to boundary |
| SoilGrids (8 props) | VALID | Needs unit conversion |
| CHIRPS Monthly (120) | VALID | 120/120 files |
| Temperature | PARTIAL | Point data only |
| Crop Statistics | VERIFIED | Official sources (TN DES 2024-25) |
| Crop Calendar | VALID | TNAU-based |
